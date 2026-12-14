"""Retrieve entitled ScienceDirect articles and render their structured XML."""

import csv
from copy import deepcopy
import hashlib
import io
import json
import os
import re
import shutil
import subprocess
import tempfile
import time
import unicodedata
import xml.etree.ElementTree as ET
from http.client import HTTPException
from itertools import chain
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.parse import quote, unquote, urljoin, urlsplit
from urllib.request import HTTPRedirectHandler, Request, build_opener


def api_key():
    value = os.environ.get("ELSEVIER_API_KEY")
    if not value and os.name == "nt":
        import winreg
        try:
            with winreg.OpenKey(winreg.HKEY_CURRENT_USER, "Environment") as reg:
                value = winreg.QueryValueEx(reg, "ELSEVIER_API_KEY")[0]
        except FileNotFoundError:
            pass
    if not value or not value.strip():
        raise ValueError("Set ELSEVIER_API_KEY in your user environment.")
    return value.strip()


def normalize_doi(value):
    value = re.sub(r"^(?:https?://(?:dx\.)?doi\.org/|doi:\s*)", "", value.strip(), flags=re.I)
    value = unquote(value).strip().lower()
    if not re.fullmatch(r"10\.\d{4,9}/[^\s?#]+", value):
        raise ValueError("invalid DOI")
    return value


def atomic_write(path, data):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as tmp:
        name = tmp.name
    try:
        Path(name).write_bytes(data)
        os.replace(name, path)
    finally:
        Path(name).unlink(missing_ok=True)


class MarkdownReview(ValueError):
    """The generated files exist but failed a Markdown delivery check."""


class SecureRedirect(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        target = urlsplit(urljoin(req.full_url, newurl))
        if target.scheme != "https" or target.username or target.password:
            raise ValueError("unexpected redirect")
        return super().redirect_request(req, fp, code, msg, headers, newurl)


def retrieve(doi, mime, key):
    url = "https://api.elsevier.com/content/article/doi/" + quote(doi, safe="/()")
    return request_bytes(url, mime, key)


def request_bytes(url, mime, key):
    if urlsplit(url).scheme != "https" or urlsplit(url).netloc != "api.elsevier.com":
        raise ValueError("unexpected Elsevier API origin")
    request = Request(url, headers={"Accept": mime, "User-Agent": "CCC-Literature-Scout/2"})
    # urllib does not forward unredirected headers to the PDF delivery host.
    if key:
        request.add_unredirected_header("X-ELS-APIKey", key)
    opener = build_opener(SecureRedirect())
    for attempt in range(3):
        try:
            with opener.open(request, timeout=45) as response:
                return response.read()
        except HTTPError as exc:
            if exc.code not in (502, 503, 504) or attempt == 2:
                raise
        except (URLError, TimeoutError, HTTPException):
            if attempt == 2:
                raise
        time.sleep(2 ** attempt)


def tag(node):
    return node.tag.rsplit("}", 1)[-1]


def plain(node):
    return "" if node is None else " ".join("".join(node.itertext()).split())


def figure_ref(link):
    return link.get("locator") or link.get("{http://www.w3.org/1999/xlink}href", "").rsplit("/", 1)[-1]


class IncompleteFigures(ValueError):
    """The text was saved, but some publisher figures still need retrieval."""


def article_images(root, original, folder, key, issues, source_dir=None):
    referenced = {figure_ref(link) for link in original.iterfind(".//{*}link")}
    needed = {figure_ref(link) for fig in original.iterfind(".//{*}figure")
              for link in fig.iterfind(".//{*}link")}
    assets = {}
    for item in root.findall("./{*}objects/{*}object"):
        ref = item.get("ref")
        mime = item.get("mimetype", "").lower()
        role = item.get("type", "").upper()
        if ref not in referenced or not mime.startswith("image/") or (role == "ALTIMG" and ref not in needed):
            continue
        needed.add(ref)
        if "THUMBNAIL" in role or "DOWNSAMPLED" in role or item.get("category") == "thumbnail":
            continue
        priority = (int("ORIGINAL" in role), int(mime == "image/svg+xml"),
                    int("HIGH" in role or item.get("category") == "high"),
                    int(item.get("width") or 0) * int(item.get("height") or 0))
        if ref not in assets or priority > assets[ref][0]:
            assets[ref] = (priority, item)
    files = {}
    pii = re.sub(r"[^A-Za-z0-9]", "", plain(root.find("./{*}coredata/{*}pii")))
    for ref in sorted(needed - assets.keys()):
        # Older articles may omit their figure files from the XML manifest.
        # Reuse a previously acquired publisher rendition with the matching PII and locator.
        if folder and pii and re.fullmatch(r"gr\d+[a-z]?", ref):
            for suffix in ("_lrg.jpg", ".jpg"):
                path = folder / "figures" / f"1-s2.0-{pii}-{ref}{suffix}"
                if path.is_file():
                    try:
                        verify_image(path.read_bytes(), ET.Element("object", mimetype="image/jpeg"), path)
                    except (ValueError, OSError):
                        continue
                    rel = path.relative_to(folder).as_posix()
                    files[ref] = rel, rel
                    break
        if ref not in files:
            issues.append(f"{ref}: publisher source image unavailable")
    for ref, (_, item) in assets.items():
        url = plain(item)
        if folder is None:
            files[ref] = (url, url)
            continue
        try:
            files[ref] = save_figure(item, folder, key, source_dir)
        except HTTPError as exc:
            if exc.code == 429:
                raise
            issues.append(f"{ref}: HTTP {exc.code}")
        except (OSError, ValueError, HTTPException, ET.ParseError) as exc:
            issues.append(f"{ref}: {exc}")
    return files


def save_figure(item, folder, key, source_dir=None):
    url = plain(item)
    parsed = urlsplit(url)
    name = parsed.path.rsplit("/", 1)[-1]
    if not parsed.path.startswith("/content/object/") or not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._-]*", name):
        raise ValueError("invalid publisher image identifier")
    path = folder / "figures" / name
    mime = item.get("mimetype").lower()
    size = int(item.get("size") or 0)
    cached = path.is_file() and (not size or path.stat().st_size == size)
    if cached:
        try:
            preview = verify_image(path.read_bytes(), item, path)
        except (ValueError, OSError, ET.ParseError):
            cached = False
    if not cached:
        if source_dir:
            for local in (source_dir / "figures" / name, source_dir / name):
                if local.resolve() == path.resolve() or not local.is_file():
                    continue
                data = local.read_bytes()
                if size and len(data) != size:
                    continue
                try:
                    preview = verify_image(data, item, path)
                except (ValueError, OSError, ET.ParseError):
                    continue
                atomic_write(path, data)
                return preview.relative_to(folder).as_posix(), path.relative_to(folder).as_posix()
        data = request_bytes(url, mime, key)
        if size and len(data) != size:
            raise ValueError(f"incomplete source image {name}")
        preview = verify_image(data, item, path)
        atomic_write(path, data)
    return preview.relative_to(folder).as_posix(), path.relative_to(folder).as_posix()


def verify_image(data, item, path):
    mime = item.get("mimetype").lower()
    if mime == "image/svg+xml":
        if ET.fromstring(data).tag != "{http://www.w3.org/2000/svg}svg":
            raise ValueError("invalid SVG")
        return path
    try:
        from PIL import Image
    except ImportError as exc:
        raise ValueError("install Pillow to verify publisher images") from exc
    with Image.open(io.BytesIO(data)) as im:
        if Image.MIME.get(im.format) != mime.replace("image/jpg", "image/jpeg"):
            raise ValueError("unexpected image format")
        if any(item.get(dim) and int(item.get(dim)) != actual
               for dim, actual in zip(("width", "height"), im.size)):
            raise ValueError("unexpected image dimensions")
        im.load()
        if im.format in ("JPEG", "PNG", "GIF", "WEBP", "AVIF"):
            return path
        preview = path.with_name(path.name + ".png")
        buf = io.BytesIO()
        im.convert("RGB").save(buf, format="PNG")
        atomic_write(preview, buf.getvalue())
        return preview


def embed_image(alt, files):
    preview, source = files
    alt = alt.replace("[", r"\[").replace("]", r"\]")
    embed = f"![{alt}]({preview})"
    return embed if preview == source else embed + f"\n\n[原图文件]({source})"


def place_cited_figures(body, floats):
    """Move a detached figure to the paragraph where the author first cites it."""
    figures = {fig.get("id"): fig for fig in floats.findall("{*}figure") if fig.get("id")}
    for section in body.iter():
        if tag(section) not in ("section", "appendix"):
            continue
        for para in section.findall("{*}para"):
            position = None
            for link in para.iter():
                for ref in (link.get("refid") or "").split():
                    fig = figures.pop(ref, None)
                    if fig is None:
                        continue
                    if position is None:
                        position = list(section).index(para) + 1
                    floats.remove(fig)
                    section.insert(position, fig)
                    position += 1


def pandoc_program():
    executable = shutil.which("pandoc")
    if not executable and os.name == "nt":
        typora = Path(os.environ.get("ProgramFiles", "C:/Program Files")) / "Typora"
        executable = next(iter(sorted(typora.glob("pandoc*/pandoc.exe"), reverse=True)), None)
    if not executable:
        try:
            from pypandoc import get_pandoc_path
            executable = get_pandoc_path()
        except (ImportError, OSError) as exc:
            raise ValueError("Markdown conversion requires Pandoc or pypandoc-binary") from exc
    return str(executable)


def convert_math(root):
    """Convert all MathML in one Pandoc call, before rendering the article."""
    nodes = root.findall(".//{http://www.w3.org/1998/Math/MathML}math")
    if not nodes:
        return

    paragraphs = []
    for node in nodes:
        math = deepcopy(node)
        math.tail = None
        paragraphs.append("<p>" + ET.tostring(math, encoding="unicode") + "</p>")
    result = subprocess.run([pandoc_program(), "-f", "html", "-t", "json"],
                            input="\n".join(paragraphs), capture_output=True, encoding="utf-8")
    if result.returncode:
        raise ValueError("Pandoc could not convert the article's MathML: " + result.stderr.strip()[:240])
    blocks = json.loads(result.stdout)["blocks"]
    if len(blocks) != len(nodes):
        raise ValueError("Pandoc returned a different number of equations")
    for index, (node, block) in enumerate(zip(nodes, blocks), 1):
        parts = block["c"]
        if block["t"] != "Para" or len(parts) != 1 or parts[0]["t"] != "Math":
            raise ValueError(f"MathML equation {index} did not convert to TeX")
        mode, tex = parts[0]["c"]
        if not tex.strip():
            raise ValueError(f"MathML equation {index} is empty")
        node[:] = []
        node.tag = "tex-math"
        # Pandoc's MathML reader emits TeX's internal spacing macro. KaTeX
        # accepts the equivalent math kern with its original mu dimension.
        # A trailing TeX control-space is layout only. After trimming it would
        # leave a backslash that escapes Markdown's closing delimiter.
        tex = re.sub(r"(?:\\\s+)+$", "", tex)
        node.text = re.sub(r"\\mspace\{(-?[\d.]+mu)\}", r"\\mkern\1 ", tex.strip())
        node.text = node.text.replace(r"\left|", r"\left\vert ").replace(r"\right|", r"\right\vert ")
        if mode["t"] == "DisplayMath":
            node.set("display", "block")

    def mark_display(element):
        # A CALS table can itself be a display. Its cell contents keep their
        # original MathML mode, as do equations embedded in figure captions.
        for child in element:
            if tag(child) == "tex-math":
                child.set("display", "block")
            elif tag(child) not in ("table", "figure"):
                mark_display(child)

    for display in root.iterfind(".//{*}display"):
        mark_display(display)
    for formula in root.iterfind(".//{*}formula"):
        maths = list(formula.iter("tex-math"))
        label = formula.find("{*}label")
        if maths and label is not None and plain(label):
            number = plain(label)
            if number.startswith("(") and number.endswith(")"):
                number = number[1:-1]
            maths[-1].set("display", "block")
            maths[-1].set("number", number)
            formula.remove(label)


SUBSCRIPT = str.maketrans("0123456789+-−=()aeioxhklmnpstjβγρφχ", "₀₁₂₃₄₅₆₇₈₉₊₋₋₌₍₎ₐₑᵢₒₓₕₖₗₘₙₚₛₜⱼᵦᵧᵨᵩᵪ")
SUPERSCRIPT = str.maketrans("0123456789+-−=()ijn", "⁰¹²³⁴⁵⁶⁷⁸⁹⁺⁻⁻⁼⁽⁾ⁱʲⁿ")


def append_script(text, node):
    value = plain(node)
    if not value:
        return text
    upper = tag(node) == "sup"
    alphabet = SUPERSCRIPT if upper else SUBSCRIPT
    if all(ord(char) in alphabet for char in value):
        return text + value.translate(alphabet)
    # Keep unsupported glyphs (such as capital TBM) in their original case.
    escapes = {"\\": r"\textbackslash{}", "^": r"\textasciicircum{}", "~": r"\textasciitilde{}"}
    literal = "".join(escapes.get(c, "\\" + c if c in "#$%&_{}" else c) for c in value)
    script = ("^" if upper else "_") + r"{\text{" + literal + "}}"
    base = re.search(r"(?P<em>\*{1,2})(?P<styled>[^\W_]+)(?P=em)$|(?P<word>[^\W_]+)$", text)
    if base:
        word = base["styled"] or base["word"]
        if base["em"] == "**":
            word = r"\mathbf{" + word + "}"
        elif not base["em"]:
            word = r"\mathrm{" + word + "}"
        return text[:base.start()] + "$" + word + script + "$"
    math = re.search(r"(?<!\$)\$([^$\n]+)\$$", text)
    if math:
        return text[:math.start()] + "${" + math[1] + "}" + script + "$"
    return text + "${}" + script + "$"


def inline(node, table_cell=False):
    if node is None:
        return ""
    name = tag(node)
    if name == "tex-math":
        # A closing dollar preceded by whitespace is literal in Pandoc Markdown.
        tex = node.text.strip()
        if table_cell and node.get("display") == "block":
            number = node.get("number")
            return r"$\displaystyle " + tex + (r"\quad (" + number + ")" if number else "") + "$"
        if node.get("number"):
            tex += r" \tag{" + node.get("number") + "}"
        if node.get("display") == "block":
            return "\n\n$$\n" + tex + "\n$$\n\n"
        return "$" + tex + "$"
    def prose(text):
        if not text or ("\n" in text and text.isspace()):
            return ""
        # Literal tags in an author's examples have already been decoded by
        # the XML parser. A Markdown reader must display these as code.
        return re.sub(r"</?[A-Za-z][\w:.-]*(?:\s+[^<>\n]*)?\s*>", lambda m: chr(96) + m[0] + chr(96),
                      re.sub(r"\s+", " ", text))

    if name == "br":
        return " / " if table_cell else "  \n"
    value = prose(node.text)
    for child in node:
        if tag(child) in ("sup", "sub", "inf"):
            value = append_script(value, child)
        else:
            value += inline(child, table_cell)
        tail = prose(child.tail)
        if value.endswith("$") and tail[:1].isdigit():
            tail = " " + tail
        value += tail
    if name == "italic":
        return "*" + value + "*"
    if name == "bold":
        return "**" + value + "**"
    if name == "list-item":
        return "\n- " + value.strip() + "\n"
    return value


ET.register_namespace("", "http://www.w3.org/1998/Math/MathML")


def render_table(group):
    """Expand CALS spans into a rectangular Markdown pipe table."""
    cols = {}
    position = 0
    for spec in group.findall("{*}colspec"):
        position = int(spec.get("colnum", position + 1))
        if spec.get("colname"):
            cols[spec.get("colname")] = position - 1
    spans = {s.get("spanname"): s for s in group.findall("{*}spanspec")}
    width = int(group.get("cols") or position)
    headers, rows = [], []
    for part in group:
        if tag(part) not in ("thead", "tbody", "tfoot"):
            continue
        cells = {}
        for row_index, row in enumerate(part.findall("{*}row")):
            col = 0
            for entry in row.findall("{*}entry"):
                while (row_index, col) in cells:
                    col += 1
                pos = spans.get(entry.get("spanname"), entry)
                start = cols.get(pos.get("namest") or entry.get("colname"), col)
                end = cols.get(pos.get("nameend"), start)
                value = " ".join(inline(entry, table_cell=True).split()).replace("|", r"\|")
                for i in range(row_index, row_index + int(entry.get("morerows", "0")) + 1):
                    for j in range(start, end + 1):
                        cells[i, j] = value
                col = end + 1
                width = max(width, col)
            target = headers if tag(part) == "thead" else rows
            target.append([cells.get((row_index, i), "") for i in range(width)])

    def line(values):
        return "| " + " | ".join(values + [""] * (width - len(values))) + " |"

    headings = [" / ".join(dict.fromkeys(row[i] for row in headers if i < len(row) and row[i]))
                for i in range(width)]
    return "\n".join([line(headings), line(["---"] * width), *(line(row) for row in rows)])


def render_blocks(node, objects, shown, level=2):
    name = tag(node)
    if name in ("section", "abstract", "acknowledgment", "appendix", "bibliography", "conflict-of-interest"):
        title = inline(node.find("{*}section-title")).strip()
        number = plain(node.find("{*}label"))
        if title:
            yield "#" * min(level, 6) + " " + (number + " " if number else "") + title
        for child in node:
            if tag(child) not in ("label", "section-title"):
                yield from render_blocks(child, objects, shown, level + 1)
    elif name in ("para", "simple-para", "display", "formula", "tex-math"):
        if node.find(".//{*}table") is None and node.find(".//{*}figure") is None:
            yield inline(node).strip()
        else:
            # CALS tables may sit inside a paragraph's display element as
            # well as in the article's floats. Keep their place in the prose.
            paragraph = deepcopy(node)
            blocks = {}
            for parent in paragraph.iter():
                for index, child in enumerate(list(parent)):
                    if tag(child) not in ("table", "figure"):
                        continue
                    marker = "\uE000" + str(len(blocks)) + "\uE001"
                    blocks[marker] = child
                    placeholder = ET.Element("placeholder")
                    placeholder.text, placeholder.tail = marker, child.tail
                    parent[index] = placeholder
            for part in re.split(r"(\uE000\d+\uE001)", inline(paragraph)):
                if part in blocks:
                    yield from render_blocks(blocks[part], objects, shown, level)
                elif part.strip():
                    yield part.strip()
    elif name == "bib-reference":
        source = plain(node.find("{*}source-text"))
        label = plain(node.find("{*}label"))
        ref = node.find("{*}reference")
        if ref is not None and any(True for _ in ref.iter("tex-math")):
            source = " ".join(inline(ref).split())
        yield "- " + (label + " " if label else "") + (source or plain(ref) or plain(node))
    elif name in ("table", "figure"):
        label = plain(node.find("{*}label"))
        caption = inline(node.find("{*}caption")).strip()
        yield " ".join(x for x in (label, caption) if x)
        for group in node.findall("{*}tgroup"):
            yield render_table(group)
        for link in node.iterfind(".//{*}link"):
            ref = figure_ref(link)
            if ref in objects and ref not in shown:
                shown.add(ref)
                yield embed_image(label or "Figure", objects[ref])
        for detail in node:
            if tag(detail) in ("table-footnote", "legend"):
                yield inline(detail).strip()
    elif name == "list-item":
        yield inline(node).strip()
    elif len(node):
        for c in node:
            yield from render_blocks(c, objects, shown, level)
    elif plain(node):
        yield plain(node)


def read_article(data, expected, *, folder=None, key=None, image_issues=None, source_dir=None, source_checks=None):
    root = ET.fromstring(data)
    core = root.find("{*}coredata")
    if core is None or plain(core.find("{*}doi")).casefold() != expected.casefold():
        raise ValueError("article identity not confirmed")
    original = root.find("{*}originalText")
    if original is None:
        raise ValueError("metadata only")
    convert_math(root)
    body = original.find(".//{*}body")
    title = inline(core.find("{*}title")).strip()
    if body is None:
        # Some older records contain a flat article in originalText.
        flat = (original.text or "").strip()
        if len(original) or len(flat) < 500 or flat == plain(core.find("{*}description")):
            raise ValueError("structured article body unavailable")
        return title, f"# {title}\n\nDOI {expected}\n\n{flat}\n"
    if not plain(body):
        raise ValueError("empty article body")
    issues = []
    objects = article_images(root, original, folder, key, issues, source_dir)
    if source_checks is not None:
        # The publisher's navigation tree repeats section headings verbatim.
        # Count the equations in the paper once, where their sections occur.
        toc_math = {m for t in original.iterfind(".//{*}item-toc-section-title") for m in t.iter("tex-math")}
        source_math = [m for m in original.iter("tex-math") if m not in toc_math]
        source_checks.update(expected_tables=len(original.findall(".//{*}table/{*}tgroup")),
                             expected_labels=[n.get("number") for n in source_math if n.get("number")],
                             expected_math=[n.text for n in source_math],
                             expected_images=len(objects))
    if image_issues is not None:
        image_issues.extend(issues)
    elif issues:
        raise IncompleteFigures("; ".join(issues))
    lines = [f"# {title}", f"DOI {expected}"]
    abstracts = original.findall(".//{*}head/{*}abstract")
    author_abstracts = [a for a in abstracts if a.get("class", "author") == "author"]
    shown = set()
    if author_abstracts:
        for abstract in author_abstracts:
            blocks = list(render_blocks(abstract, objects, shown))
            if blocks and not blocks[0].startswith("#"):
                lines.append("## Abstract")
            lines.extend(blocks)
    else:
        abstract = inline(core.find("{*}description")).strip()
        if abstract:
            lines.extend(["## Abstract", abstract])
    for abstract in abstracts:
        if abstract not in author_abstracts:
            lines.extend(render_blocks(abstract, objects, shown))
    floats = original.find(".//{*}floats")
    if floats is not None:
        place_cited_figures(body, floats)
    lines.extend(render_blocks(body, objects, shown))
    if floats is not None and len(floats):
        lines.append("## Figures and tables")
        lines.extend(render_blocks(floats, objects, shown))
    for fig in original.iterfind(".//{*}figure"):
        if any(figure_ref(link) not in shown for link in fig.iterfind(".//{*}link")):
            lines.extend(render_blocks(fig, objects, shown))
    portraits = {figure_ref(link) for bio in original.iterfind(".//{*}biography")
                 for link in bio.iterfind(".//{*}link")}
    for ref in sorted(objects.keys() - shown):
        lines.append(embed_image("Author biography" if ref in portraits else ref, objects[ref]))
    if issues:
        lines.extend(["## 待补原图", *["- " + issue for issue in issues]])
    refs = original.find(".//{*}bibliography")
    if refs is not None:
        lines.extend(render_blocks(refs, objects, shown))
    return title, "\n\n".join(x for x in lines if x.strip()) + "\n"


def folder_for(root, doi):
    name = re.sub(r"[^a-zA-Z0-9._-]+", "_", doi)[:95]
    return Path(root) / (name + "-" + hashlib.sha256(doi.encode()).hexdigest()[:10])


def fetch_xml(doi, root, key, *, source=None):
    from paper_markdown_check import check_package
    folder = folder_for(root, doi)
    xml, md = folder / "article.xml", folder / "article.md"
    if source is not None:
        data = source.read_bytes()
    else:
        data = xml.read_bytes() if xml.exists() else retrieve(doi, "text/xml", key)
    issues = []
    checks = {}
    title, markdown = read_article(data, doi, folder=folder, key=key, image_issues=issues,
                                   source_dir=source.parent if source is not None else None, source_checks=checks)
    if not xml.exists() or (source is not None and xml.read_bytes() != data):
        atomic_write(xml, data)
    atomic_write(md, markdown.encode("utf-8"))
    report = check_package(md, **checks, source_sha=hashlib.sha256(data).hexdigest(), notes=issues)
    if issues:
        raise IncompleteFigures("; ".join(issues))
    if report["issues"]:
        raise MarkdownReview("; ".join(report["issues"]))
    return title


def fetch_pdf(doi, root, key):
    path = folder_for(root, doi) / "article.pdf"
    try:
        import pymupdf
    except ImportError as exc:
        raise ValueError("install PyMuPDF to validate the publisher PDF") from exc
    data = path.read_bytes() if path.is_file() else retrieve(doi, "application/pdf", key)
    if b"%PDF-" not in data[:512] or b"%%EOF" not in data[-8192:]:
        raise ValueError("publisher did not return a complete PDF")
    try:
        with pymupdf.open(stream=data, filetype="pdf") as doc:
            if doc.needs_pass or not len(doc):
                raise ValueError("unreadable PDF")
            if len(doc) == 1:
                raise ValueError("single-page PDF; full text unverified")
            first = " ".join(page.get_text() for page in doc.pages(0, min(len(doc), 2)))
            metadata = doc.get_xml_metadata()
    except pymupdf.FileDataError as exc:
        raise ValueError("invalid publisher PDF") from exc
    fingerprint = "".join(unicodedata.normalize("NFKC", first + metadata).split()).casefold()
    if doi.casefold() not in fingerprint:
        raise ValueError("PDF DOI not confirmed")
    if not path.exists():
        atomic_write(path, data)


def matrix_dois(paths):
    for path in paths:
        with open(path, encoding="utf-8-sig", newline="") as stream:
            reader = csv.DictReader(stream)
            field = next((f for f in reader.fieldnames or [] if f.strip().lower() == "doi"), None)
            if not field:
                raise ValueError(f"Missing DOI column in {path}")
            for row in reader:
                if row.get(field):
                    yield row[field]


def run_batch(dois, matrices, output, pdf=False):
    key = api_key()
    root = Path(output)
    seen, rows = set(), []
    paused = ""
    for value in chain(dois, matrix_dois(matrices)):
        try:
            doi = normalize_doi(value)
        except ValueError:
            rows.append((value, "invalid DOI", "", "", ""))
            continue
        if doi in seen:
            continue
        seen.add(doi)
        if paused:
            rows.append((doi, "pending after " + paused, "", "", ""))
            continue
        folder = folder_for(root, doi)
        problems = []
        confirmed = set()
        formats = [("XML", fetch_xml)]
        if pdf:
            formats.append(("PDF", fetch_pdf))
        for fmt, fetch_format in formats:
            try:
                fetch_format(doi, root, key)
                confirmed.update(("article.xml", "article.md") if fmt == "XML" else ("article.pdf",))
            except IncompleteFigures as exc:
                confirmed.update(("article.xml", "article.md"))
                problems.append(f"missing source images: {exc}")
            except MarkdownReview as exc:
                confirmed.update(("article.xml", "article.md"))
                problems.append(f"Markdown requires review: {exc}")
            except HTTPError as exc:
                problems.append(f"{fmt} HTTP {exc.code}")
                # A subscription failure may only affect one article.
                reason = (exc.headers.get("X-ELS-Status", "") if exc.headers else "").casefold()
                if exc.code == 429 or (exc.code == 401 and "invalid api key" in reason):
                    paused = f"HTTP {exc.code}"
                    break
            except (ValueError, ET.ParseError, OSError, HTTPException) as exc:
                problems.append(f"{fmt} {exc}")
                if str(exc) == "article identity not confirmed":
                    break
        status = "; ".join(problems) if problems else "ok"
        rows.append((doi, status, *[(folder / f).relative_to(root).as_posix() if f in confirmed else ""
                                    for f in ("article.xml", "article.md", "article.pdf")]))
        time.sleep(0.5)
    stream = io.StringIO(newline="")
    writer = csv.writer(stream)
    writer.writerow(("DOI", "status", "XML", "Markdown", "PDF"))
    writer.writerows(rows)
    atomic_write(root / "manifest.csv", stream.getvalue().encode("utf-8-sig"))
    print(f"Elsevier: {len(rows)} records, {sum(bool(r[2]) for r in rows)} full-text XML, "
          f"{sum(bool(r[4]) for r in rows)} verified PDFs. {root / 'manifest.csv'}")

"""Produce a portable, checked Markdown package from a local scholarly PDF."""
import argparse
import hashlib
from html import unescape
import json
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import unicodedata
from urllib.parse import unquote
import xml.etree.ElementTree as ET

from lxml import html
import pymupdf

ROOT = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(ROOT / "skills/ccc-literature-scout"))
from elsevier_fulltext import append_script, atomic_write, inline
from paper_markdown_check import check_package


def normalized(value):
    return "".join(unicodedata.normalize("NFKC", value or "").split()).casefold()


def page_rect(page, bbox):
    bounds = page.rect
    rect = pymupdf.Rect(*(x * (bounds.width if i % 2 == 0 else bounds.height) for i, x in enumerate(bbox)))
    return rect & bounds


def save_embedded(pdf, xref, output, saved):
    if xref not in saved:
        asset = pdf.extract_image(xref)
        if not asset:
            return None
        data, ext = asset["image"], asset["ext"]
        if not re.fullmatch("[a-zA-Z0-9]+", ext):
            raise ValueError("Unexpected embedded image format")
        path = Path("source-images") / f"xref-{xref}.{ext}"
        atomic_write(output / path, data)
        saved[xref] = dict(file=path.as_posix(), sha256=hashlib.sha256(data).hexdigest(),
                           width=asset["width"], height=asset["height"])
        if asset.get("smask") and asset["smask"] != xref:
            mask = save_embedded(pdf, asset["smask"], output, saved)
            if mask:
                saved[xref]["soft_mask"] = mask["file"]
    return saved[xref]


def html_table(markup, page, rect, notes):
    table = html.fragment_fromstring(markup)
    source = table.xpath("./tr|./thead/tr|./tbody/tr|./tfoot/tr")
    grid = {}
    spanned = []
    header_depth = len(table.xpath("./thead/tr"))
    for i, row in enumerate(source):
        col = 0
        for cell in row.xpath("./td|./th"):
            while (i, col) in grid:
                col += 1
            height, width = (int(cell.get(attr, 1)) for attr in ("rowspan", "colspan"))
            if not header_depth and i == 0 and height > 1 and width == 1 and cell is row[0]:
                header_depth = height if row.xpath("./td[@colspan]|./th[@colspan]") else 1
            cell.tail = None
            value = " ".join(inline(ET.fromstring(html.tostring(cell, method="xml")), table_cell=True).split())
            for y in range(i, i + height):
                for x in range(col, col + width):
                    grid[y, x] = value
            if height > 1 and width == 1:
                spanned.append((i, col, height, value))
            col += width
    if not grid:
        raise ValueError("Empty PDF table")
    columns = 1 + max(x for _, x in grid)
    header_depth = min(len(source), header_depth or 1)
    # Some OCR exports put every activation/value in a single tall cell.
    # Split only when the selectable PDF verifies all values in order.
    if spanned:
        native = page.find_tables(clip=(rect + (-3, -3, 3, 3)) & page.rect).tables
        candidates = [t for t in native if (t.row_count, t.col_count) == (len(source), columns)]
        if len(candidates) == 1:
            values = candidates[0].extract()
            for y, x, count, text in spanned:
                entries = [(r[x] or "").strip() for r in values[y:y + count]]
                if len(entries) == count and all(entries) and normalized("".join(entries)) == normalized(text):
                    for offset, v in enumerate(entries):
                        grid[y + offset, x] = v
        for y, x, count, text in spanned:
            if count > 2 and len(text.split()) >= count and grid[y, x] == text:
                notes.append(f"第 {page.number + 1} 页跨行单元格需对照 PDF 原表")
    headers = [" / ".join(dict.fromkeys(grid[y, x] for y in range(header_depth) if grid.get((y, x))))
               for x in range(columns)]
    rows = [headers, ["---"] * columns] + [[grid.get((y, x), "") for x in range(columns)]
                                          for y in range(header_depth, len(source))]
    return "\n".join("| " + " | ".join(v.replace("|", r"\|") for v in row) + " |" for row in rows)


def clean_inline(text, repairs, notes):
    # Chinese category placeholders in annotation schemes are literal text.
    text = re.sub(r"(?<!\x60)<([\u3400-\u9fff]{1,16})>(?!\x60)",
                  lambda m: chr(96) + m[0] + chr(96), text)
    # MinerU adds styled wrappers to page footnotes and textual indices.
    text = re.sub(r"</?(?:small|span)\b[^>]*>", "", text, flags=re.I)
    text = re.sub(r"</?(?:strong|b)>", "**", text, flags=re.I)
    text = re.sub(r"</?(?:em|i)>", "*", text, flags=re.I)
    text = re.sub(r"</?(?:u|details|summary|div)\b[^>]*>", "", text, flags=re.I)
    text = re.sub(r"""<a\s+href=["'](https?://[^"']+)["'][^>]*>(.*?)</a>""",
                  lambda m: "[" + m[2] + "](<" + m[1] + ">)", text, flags=re.I | re.S)
    text = re.sub(r"&lt;(/?[A-Za-z][\w-]*)&gt;",
                  lambda m: chr(96) + unescape(m[0]) + chr(96), text)
    text = re.sub(r"(\${1,2})([^$]*?&(?:gt|lt);[^$]*?)\1",
                  lambda m: m[1] + unescape(m[2]) + m[1], text)
    pattern = re.compile(r"<(sup|sub)>([^<>]*)</\1>", re.I)
    out, end = "", 0
    for m in pattern.finditer(text):
        element = ET.Element(m[1].lower())
        element.text = html.fromstring("<span>" + m[2] + "</span>").text_content()
        out = append_script(out + text[end:m.start()], element)
        end = m.end()
    text = out + text[end:]
    def operator(match):
        left, right = match.groups()
        nearby = text[max(0, match.start() - 3500):match.start()]
        equations = re.findall(r"(?<!\\)\$\$(.*?)\$\$", nearby, re.S)
        ops = set()
        if equations:
            last = re.sub(r"\s+", "", equations[-1])
            ops.update(re.findall(r"(?<![A-Za-z])" + left + r"(\\cdot|\\times)" + right + r"(?![A-Za-z])", last))
        if len(ops) != 1:
            notes.append(f"正文 {match[0]} 的运算符需对照 PDF")
            return match[0]
        fixed = "$" + left + " " + ops.pop() + " " + right + "$"
        repairs.append(dict(recognized=match[0], rendered=fixed, evidence="相邻独立公式中的同一乘积"))
        return fixed
    text = re.sub(r"\b([A-Za-z]{1,4})\\\$([A-Za-z]{1,4})\b", operator, text)
    # A pair of dollars inside prose may close one inline formula and open
    # the next, e.g. adjacent superscripted references in Chinese papers.
    # Searching across paragraphs would pair it with a genuine display fence.
    text = re.sub(r"(?m)^[ \t]*\$\$([^\n$]+)\$\$[ \t]*$",
                  lambda m: "$$\n" + m[1].strip() + "\n$$", text)
    text = re.sub(r"(?<=[^\s$])\$\$(?=[^\s$])", "$ $", text)
    return re.sub(r"\\;(?=\s*\^\{\\circ\})", r"\\;{}", text)


def build(source, parsed, output, sha):
    from zotero_batch import validate_result
    raw = (parsed / "markdown.md").read_text("utf8")
    structure = json.loads((parsed / "structured_content.json").read_text("utf8"))
    notes, figures, table_count, table_pages, eq_blocks = [], [], 0, [], 0
    source_bytes = source.read_bytes()
    if hashlib.sha256(source_bytes).hexdigest() != sha:
        raise ValueError("PDF changed during conversion")
    output.mkdir(parents=True, exist_ok=True)
    with pymupdf.open(source) as pdf, pymupdf.open() as original_figures:
        saved_rasters = {}
        source_check = validate_result(parsed, len(pdf))
        notes.extend(source_check["warnings"])
        if [p["page_idx"] for p in structure["pages"]] != list(range(len(pdf))):
            raise ValueError("PDF 页序或页数不完整")
        for p in structure["pages"]:
            page = pdf[p["page_idx"]]
            page_images = None
            for b in p["blocks"]:
                kind, content = b["type"], b.get("content", "").strip()
                if kind == "equation":
                    eq_blocks += 1
                if kind not in ("image", "chart", "table"):
                    continue
                rect = page_rect(page, b["bbox"])
                caption = " ".join(c.get("content", "") for c in b.get("captions", []))
                image = b.get("image_source")
                figure_as_table = kind == "table" and re.match(r"\s*(?:fig(?:ure)?\.?\s*\d|图\s*\d)", caption, re.I) and image
                if kind == "table" and not figure_as_table:
                    table_count += 1
                    table_pages.append(page.number + 1)
                    if content and content in raw and content.lstrip().lower().startswith("<table"):
                        raw = raw.replace(content, html_table(content, page, rect, notes), 1)
                    elif not content.lstrip().startswith("|"):
                        notes.append(f"第 {page.number + 1} 页存在未形成可编辑表格的区域")
                    continue
                if figure_as_table and content and content in raw and image not in raw:
                    raw = raw.replace(content, f"![]({image})", 1)
                if not image or rect.is_empty:
                    notes.append(f"第 {page.number + 1} 页图件缺少预览或位置")
                    continue
                dest = original_figures.new_page(width=rect.width, height=rect.height)
                dest.show_pdf_page(dest.rect, pdf, page.number, clip=rect)
                if page_images is None:
                    page_images = page.get_image_info(xrefs=True)
                components = {}
                for obj in page_images:
                    xref = obj.get("xref", 0)
                    placed = pymupdf.Rect(obj["bbox"]) * page.rotation_matrix
                    overlap = (placed & rect).get_area()
                    if xref and overlap > 0.5 * min(placed.get_area(), rect.get_area()):
                        raster = save_embedded(pdf, xref, output, saved_rasters)
                        if raster:
                            components[xref] = raster
                figures.append(dict(image=image, page=page.number + 1, clip_page=len(original_figures),
                                    bbox=b["bbox"], caption=caption, embedded_rasters=list(components.values())))
        if original_figures.page_count:
            atomic_write(output / "figure-originals.pdf", original_figures.tobytes(garbage=3, deflate=True))
        page_count = len(pdf)
    atomic_write(output / "source.pdf", source_bytes)
    repairs = []
    raw = clean_inline(raw, repairs, notes)
    by_image = {r["image"]: r for r in figures}
    images_seen = set()
    def image_link(match):
        rel = unquote(match[2].strip("<>"))
        src = (parsed / rel).resolve()
        if not src.is_relative_to(parsed.resolve()) or not src.is_file():
            raise ValueError(f"缺少原文插图 {rel}")
        dest = output / src.relative_to(parsed.resolve())
        atomic_write(dest, src.read_bytes())
        images_seen.add(rel)
        record = by_image.get(rel)
        if not record:
            return match[0]
        links = (f"[PDF 原图](figure-originals.pdf#page={record['clip_page']})"
                 + f" · [原文第 {record['page']} 页](source.pdf#page={record['page']})")
        rasters = record["embedded_rasters"]
        if len(rasters) == 1 and "soft_mask" not in rasters[0]:
            links += f" · [PDF 内嵌位图]({rasters[0]['file']})"
        return match[0] + "\n\n" + links
    raw = re.sub(r"!\[([^\]]*)\]\(([^)\n]+)\)", image_link, raw)
    for ref in by_image.keys() - images_seen:
        notes.append("未在正文找到图件 " + ref)
    md = output / "article.md"
    atomic_write(md, raw.encode("utf8"))
    atomic_write(output / "figure-sources.json", json.dumps(figures, ensure_ascii=False, indent=2).encode("utf8"))
    report = check_package(md, expected_tables=table_count, expected_images=len(figures), source_sha=sha, notes=notes)
    if eq_blocks != report["display_math"]:
        report["issues"].append(f"版面标注 {eq_blocks} 个独立公式，Markdown 读出 {report['display_math']} 个")
        report["status"] = "review"
    report.update(pdf_pages=page_count, table_pages=table_pages, source_figure_regions=len(figures),
                  embedded_rasters=len(saved_rasters), operator_repairs=repairs,
                  text_recognition="MinerU；OCR 数值及科学含义需以 PDF 原页为准")
    atomic_write(output / "markdown-quality.json", json.dumps(report, ensure_ascii=False, indent=2).encode("utf8"))
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pdf", required=True, nargs="+", type=Path)
    parser.add_argument("-o", "--output-dir", type=Path, required=True)
    parser.add_argument("--tier", choices=["standard", "advanced", "basic"], default="standard")
    args = parser.parse_args()
    mineru = ROOT / "tools/mineru"
    sys.path.insert(0, str(mineru))
    import zotero_batch
    failed = False
    for source in args.pdf:
        try:
            sha = zotero_batch.digest(source)
            target = args.output_dir / (source.stem + "-" + sha[:12])
            cached = zotero_batch.document_dir(ROOT / "literature_corpus", sha)
            with tempfile.TemporaryDirectory(prefix="paper-pdf-md-") as temp:
                parsed = Path(temp) / "result"
                if args.tier == "standard" and (cached / "markdown.md").is_file():
                    try:
                        with pymupdf.open(source) as doc:
                            zotero_batch.validate_result(cached, len(doc))
                        parsed = cached
                    except (OSError, ValueError, KeyError):
                        pass
                if parsed != cached:
                    subprocess.run([sys.executable, str(mineru / "convert.py"), str(source.resolve()),
                                    "--output", str(parsed), "--tier", args.tier], check=True)
                report = build(source, parsed, target, sha)
            print(f"{report['status']}  {target / 'article.md'}", flush=True)
            failed |= report["status"] != "passed"
        except (OSError, ValueError, RuntimeError, subprocess.SubprocessError) as exc:
            print(f"{source}：{exc}", file=sys.stderr, flush=True)
            failed = True
    return int(failed)


if __name__ == "__main__":
    raise SystemExit(main())

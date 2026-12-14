"""Parse the delivered Markdown and verify local assets and source coverage."""

import hashlib
import io
import json
import re
import shutil
import subprocess
from collections import Counter
from pathlib import Path
from urllib.parse import unquote
import xml.etree.ElementTree as ET

from markdown_it import MarkdownIt
from PIL import Image

from elsevier_fulltext import atomic_write, pandoc_program


def walk(node):
    if isinstance(node, dict):
        yield node
        for child in node.values():
            yield from walk(child)
    elif isinstance(node, list):
        for child in node:
            yield from walk(child)


def check_package(md, *, expected_tables=None, expected_labels=None, expected_math=None,
                  expected_images=None, source_sha=None, notes=()):
    text = md.read_text(encoding="utf-8")
    parsed = subprocess.run([pandoc_program(), "-f", "markdown+tex_math_dollars+pipe_tables", "-t", "json"],
                            input=text, capture_output=True, encoding="utf-8", check=True)
    nodes = list(walk(json.loads(parsed.stdout)["blocks"]))
    kinds = Counter(node.get("t") for node in nodes)
    warnings = list(notes)
    # Inspect printable text as well as raw nodes. Readers with HTML disabled
    # reveal accidental tags as literal text, including escaped tags.
    html_tag = re.compile(r"</?(?:table|thead|tbody|tfoot|tr|td|th|sup|sub|math|mrow|span|div|br|small|bold|italic|em|strong|p|b|i)\b[^<>]*>", re.I)
    if any(node.get("t") in ("RawInline", "RawBlock") and node["c"][0] == "html" for node in nodes):
        warnings.append("正文含原始 HTML 块或行内标签")
    if any(html_tag.search(node["c"]) for node in nodes if node.get("t") == "Str"):
        warnings.append("正文存在按文本显示的标签")
    safe = MarkdownIt("commonmark", {"html": False}).enable("table")
    tables = sum(t.type == "table_open" for t in safe.parse(text))
    if tables != kinds["Table"] or (expected_tables is not None and tables != expected_tables):
        warnings.append(f"表格数量需复核：Markdown {tables}，Pandoc {kinds['Table']}，来源 {expected_tables}")
    maths = [node["c"] for node in nodes if node.get("t") == "Math"]
    labels = [n for mode, tex in maths if mode["t"] == "DisplayMath" for n in re.findall(r"\\tag\*?\{([^{}]+)\}", tex)]
    if expected_labels is not None and Counter(labels) != Counter(expected_labels):
        warnings.append("公式编号与来源不一致")
    if expected_math is not None:
        norm = lambda tex: re.sub(r"\s+", "", re.sub(r"\\tag\{[^}]+\}$", "", tex))
        missing = Counter(map(norm, expected_math)) - Counter(norm(tex) for _, tex in maths)
        if missing:
            warnings.append(f"未找齐来源中的 {sum(missing.values())} 处公式")
    if maths:
        katex = Path(__file__).resolve().parents[2] / "hub/vendor/katex.min.js"
        node_exe = shutil.which("node")
        if node_exe and katex.is_file():
            js = ("const k=require(process.argv[1]);const a=JSON.parse(require('fs').readFileSync(0,'utf8'));"
                  "a.forEach(([m,t],i)=>{try{k.renderToString(t,{displayMode:m.t==='DisplayMath',"
                  "throwOnError:true,strict:'ignore'})}catch(e){console.log((i+1)+' '+e.message)}})")
            result = subprocess.run([node_exe, "-e", js, str(katex)], input=json.dumps(maths), capture_output=True,
                                    encoding="utf-8", check=True)
            warnings.extend("公式排版待核 " + msg for msg in result.stdout.splitlines() if msg)
        else:
            warnings.append("本机缺少 KaTeX 或 Node，公式尚未完成排版验证")
    links = [node["c"][2][0] for node in nodes if node.get("t") == "Image"]
    if expected_images is not None and len(links) != expected_images:
        warnings.append(f"插图引用数量需复核：解析 {len(links)}，来源 {expected_images}")
    for link in dict.fromkeys(links):
        asset = (md.parent / unquote(link)).resolve()
        if not asset.is_relative_to(md.parent.resolve()) or not asset.is_file():
            warnings.append("缺少离线图片 " + link)
            continue
        try:
            if asset.suffix.lower() == ".svg":
                if ET.parse(asset).getroot().tag.rsplit("}", 1)[-1] != "svg":
                    raise ValueError("非 SVG 图像")
            else:
                with Image.open(io.BytesIO(asset.read_bytes())) as image:
                    image.load()
        except (ValueError, OSError, ET.ParseError) as exc:
            warnings.append(f"图像无法解码 {link}：{exc}")
    report = dict(status="review" if warnings else "passed", source_sha256=source_sha,
                  markdown_sha256=hashlib.sha256(md.read_bytes()).hexdigest(), tables=tables,
                  inline_math=sum(mode["t"] == "InlineMath" for mode, _ in maths),
                  display_math=sum(mode["t"] == "DisplayMath" for mode, _ in maths),
                  equation_labels=labels, image_references=len(links), issues=warnings)
    atomic_write(md.parent / "markdown-quality.json", json.dumps(report, ensure_ascii=False, indent=2).encode("utf-8"))
    return report

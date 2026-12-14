"""Publish a thematic library built by build_library.py to a Vivid workbench."""
import argparse
import csv
import hashlib
import os
import re
import tempfile
from collections import defaultdict
from html import escape
from pathlib import Path
from urllib.parse import quote

HEADER = "<!-- vivid-domain-library -->"
NAV = re.compile(r'(<nav\b[^>]*\bclass="topnav"[^>]*>)(.*?)(</nav>)', re.S)
PICTURES = {".png", ".jpg", ".jpeg", ".webp", ".gif", ".avif"}


def read_csv(path):
    with path.open(encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream))


def save(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as stream:
        temporary = Path(stream.name)
        stream.write(data)
    try:
        os.replace(temporary, path)
    finally:
        temporary.unlink(missing_ok=True)


def navigation(path, slug, topic):
    page = path.read_bytes().decode("utf-8")
    nav = NAV.search(page)
    if not nav:
        raise ValueError(f"未找到 Vivid 图库导航: {path}")
    ident = f'paper-topic-{slug}'
    url = f'paper-topics/{slug}/index.html'
    link = f'<a class="nav-tab domain-link" id="{ident}" href="{url}">{escape(topic)}</a>'
    old = re.compile(r'<a\b[^>]*\bid="' + ident + r'"[^>]*>.*?</a>', re.S)
    links = nav[2]
    if f'id="{ident}"' in links:
        links, count = old.subn(lambda _: link, links)
        if count != 1:
            raise ValueError(f"专题导航标识冲突: {path}")
    else:
        links += link
    return (page[:nav.start(2)] + links + page[nav.end(2):]).encode("utf-8")


def render(library, roots, title, output):
    papers = read_csv(library / "papers.csv")
    entries = defaultdict(list)
    for row in read_csv(library / "figures.csv"):
        entries[row["paper_id"]].append(row)
    if set(entries).difference(p["paper_id"] for p in papers):
        raise ValueError("figures.csv 含有 papers.csv 中找不到的论文")
    parts = [HEADER, '<!doctype html><html lang="zh-CN"><meta charset="utf-8">',
             '<meta name="viewport" content="width=device-width,initial-scale=1">',
             '<title>' + escape(title) + '</title>',
             '<style>body{font:16px system-ui;max-width:75em;margin:2em auto;padding:0 1em}'
             'section{display:grid;grid-template-columns:repeat(auto-fill,minmax(230px,1fr));gap:1em}'
             'figure{margin:0}img{width:100%;height:180px;object-fit:contain}</style>',
             '<a href="../../index.html">返回 Vivid 工作台</a><h1>' + escape(title) + '</h1>']
    for p in papers:
        key = p["paper_id"]
        parts.append('<h2>' + escape(p["title"] or key) + '</h2>')
        if re.fullmatch(r"10\.\d{4,9}/\S+", key, re.I):
            parts.append('<a href="https://doi.org/' + escape(quote(key, safe="/")) + '">论文原文</a>')
        else:
            parts.append('<p>' + escape(key) + '</p>')
        parts.append('<section>')
        for f in entries[key]:
            # The library builder writes absolute source file paths.
            path = Path(f["image"]).resolve()
            if not any(path.is_relative_to(root) for root in roots):
                raise ValueError(f"图像位于 --source-root 以外: {path}")
            image = '原图缺失或需转换为浏览器支持的位图'
            if path.is_file() and path.suffix.lower() in PICTURES:
                data = path.read_bytes()
                filename = hashlib.sha256(data).hexdigest() + path.suffix.lower()
                asset = output / 'assets' / filename
                if not asset.is_file():
                    save(asset, data)
                url = 'assets/' + filename
                image = f'<a href="{url}"><img loading="lazy" src="{url}" alt=""></a>'
            detail = ' · '.join(v for v in (f['label'], f['caption']) if v)
            parts.append('<figure>' + image + '<figcaption>第 ' + escape(f['page'] or '？') +
                         ' 页 · ' + escape(detail or '图注待核对') + '</figcaption></figure>')
        parts.append('</section>')
    return ('\n'.join(parts) + '</html>').encode('utf-8')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--library", required=True, type=Path)
    parser.add_argument("--workbench", required=True, type=Path)
    parser.add_argument("--source-root", action="append", required=True, type=Path)
    parser.add_argument("--topic", required=True)
    parser.add_argument("--slug", required=True)
    args = parser.parse_args()
    if not re.fullmatch("[a-z0-9][a-z0-9-]{0,63}", args.slug):
        parser.error("slug 使用 1–64 位小写字母、数字或连字符")
    base = args.workbench.resolve()
    output = (base / "paper-topics" / args.slug).resolve()
    if not output.is_relative_to(base):
        parser.error("专题目录超出工作台")
    landing = output / "index.html"
    if output.exists() and not (landing.is_file() and landing.read_bytes().startswith(HEADER.encode())):
        parser.error("此 slug 已被其他目录占用，请更换")
    pages = [base / name for name in ("index.html", "architecture.html")]
    updates = {p: navigation(p, args.slug, args.topic) for p in pages}
    roots = [path.resolve(strict=True) for path in args.source_root]
    output.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=output.parent) as scratch:
        stage = Path(scratch) / "topic"
        save(stage / "index.html", render(args.library, roots, args.topic, stage))
        if output.exists():
            for asset in (stage / "assets").glob("*"):
                dest = output / "assets" / asset.name
                dest.parent.mkdir(exist_ok=True)
                os.replace(asset, dest)
            os.replace(stage / "index.html", landing)
        else:
            os.replace(stage, output)
    for path, data in updates.items():
        if path.read_bytes() != data:
            save(path, data)
    print(landing)


if __name__ == "__main__":
    main()

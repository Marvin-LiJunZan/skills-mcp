"""Build a local, source-linked figure collection from Zotero or paper2assets."""
import argparse
import csv
import hashlib
import json
import re
from collections import defaultdict
from html import escape
from pathlib import Path


def read_json(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))


def save_csv(path, columns, rows):
    with path.open("w", newline="", encoding="utf-8-sig") as stream:
        writer = csv.DictWriter(stream, fieldnames=columns)
        writer.writeheader()
        writer.writerows(rows)


def local_path(root, name):
    path = (root / name).resolve()
    if not path.is_relative_to(root.resolve()):
        raise ValueError(f"Unexpected file outside source: {name}")
    return path


def from_collection(catalog, collection):
    matched = False
    with catalog.open(encoding="utf-8-sig") as stream:
        for line in stream:
            r = json.loads(line)
            if not any(collection in (c["path"], c["key"]) for c in r["collections"]):
                continue
            matched = True
            key = r.get("doi") or r["library_route"] + "/" + (r.get("parent_key") or r["attachment_key"])
            md = local_path(catalog.parent, r["markdown"]) if r.get("markdown") else None
            items = []
            if md and md.is_file() and (md.parent / "assets.json").is_file():
                for a in read_json(md.parent / "assets.json")["assets"]:
                    if a.get("kind") not in ("image", "figure", "chart", "table") or not a.get("file"):
                        continue
                    caption = " ".join(c["content"] for c in a.get("captions", []) if c.get("content"))
                    items.append((a.get("page_number"), "", caption, local_path(md.parent, a["file"]), a["kind"]))
            yield key, r.get("title",""), r.get("date",""), str(md) if md and md.is_file() else "", items
    if not matched:
        raise ValueError("Collection not found in catalog; use the full collection path or key.")


def from_bundle(bundle):
    meta = bundle / "assets/meta"
    r = read_json(meta / "metadata.json")
    key = r.get("doi") or r.get("paper_url") or r.get("title") or str(bundle.resolve())
    items = [(a.get("page"), a.get("caption_label",""), a.get("caption",""),
              local_path(bundle, a["file"]), "figure") for a in read_json(meta / "figures.json")]
    full = meta / "text.txt"
    yield key, r.get("title",""), r.get("year",""), str(full.resolve()) if full.is_file() else "", items


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    source = parser.add_mutually_exclusive_group(required=True)
    source.add_argument("--catalog", type=Path)
    source.add_argument("--bundle", type=Path, action="append")
    parser.add_argument("--collection")
    parser.add_argument("--out", required=True, type=Path)
    args = parser.parse_args()
    if args.catalog and not args.collection:
        parser.error("--catalog requires --collection")
    records = from_collection(args.catalog, args.collection) if args.catalog else (
        r for b in args.bundle for r in from_bundle(b))
    papers = {}
    figures = {}
    groups = defaultdict(list)
    title = args.collection or "专题文献图表"
    for key, name, date, full, items in records:
        key = str(key).strip()
        paper = papers.setdefault(key, dict(paper_id=key, title=name, year="", fulltext=""))
        year = re.search(r"\b(?:19|20)\d{2}\b", str(date))
        paper["year"] = paper["year"] or (year[0] if year else "")
        paper["fulltext"] = paper["fulltext"] or full
        for page, label, caption, image, kind in items:
            # Distinct versions/crops of a paper remain inspectable.
            uid = hashlib.sha256((key + "|" + str(image) + "|" + str(page)).encode()).hexdigest()[:20]
            if uid in figures:
                continue
            figures[uid] = dict(figure_id=uid, paper_id=key, title=name, page=page, label=label,
                                caption=caption, kind=kind, image=str(image), exists=image.is_file(),
                                source_text=full, review="candidate")
            groups[key].append(figures[uid])
    args.out.mkdir(parents=True, exist_ok=True)
    save_csv(args.out/"papers.csv", ["paper_id","title","year","fulltext"], papers.values())
    save_csv(args.out/"figures.csv", ["figure_id","paper_id","title","page","label","caption","kind","image","exists","source_text","review"], figures.values())
    doc = ['<!doctype html><html lang="zh-CN"><meta charset="utf-8"><title>'+escape(title)+'</title>',
           '<style>body{font:16px system-ui;max-width:70em;margin:2em auto;padding:0 1em}section{display:grid;grid-template-columns:repeat(auto-fill,minmax(230px,1fr));gap:1em}figure{margin:0}img{width:100%;height:160px;object-fit:contain}figcaption{font-size:.9em}h2{margin-top:2em}</style>',
           f'<h1>{escape(title)}</h1><p>{len(papers)} 篇馆藏条目 · {len(figures)} 条候选图表记录</p>']
    for key,p in papers.items():
        doc.append('<h2>'+escape(p["title"] or key)+'</h2>')
        if p["fulltext"]:
            doc.append('<a href="'+escape(Path(p["fulltext"]).as_uri())+'">打开本地全文</a>')
        doc.append('<section>')
        for f in groups[key]:
            url=escape(Path(f["image"]).as_uri())
            img=f'<a href="{url}"><img loading="lazy" src="{url}" alt=""></a>' if f["exists"] else '缺少图片文件'
            desc=escape(f["caption"] or f["label"] or '图注待核对')
            doc.append(f'<figure>{img}<figcaption>第 {escape(str(f["page"] or "？"))} 页 · {desc}</figcaption></figure>')
        doc.append('</section>')
    (args.out/"gallery.html").write_text('\n'.join(doc)+'</html>',encoding="utf-8")
    print(f"{len(papers)} papers; {len(figures)} candidates; {sum(f['exists'] for f in figures.values())} files found")


if __name__ == "__main__":
    main()

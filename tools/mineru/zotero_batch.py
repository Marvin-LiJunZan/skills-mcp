"""Read Zotero through its local API; build a resumable, content-addressed corpus."""
import argparse
from collections import defaultdict
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import sqlite3
import subprocess
import sys
import time
import urllib.parse
import urllib.request

from convert import ROOT, PYTHON, environment

DEFAULT_OUTPUT = ROOT / "literature_corpus"
API = "http://127.0.0.1:23119/api"
OPENER = urllib.request.build_opener(urllib.request.ProxyHandler({}))


def now():
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def write_json(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    content = json.dumps(value, ensure_ascii=False, indent=2)
    if path.is_file() and path.read_text(encoding="utf-8") == content:
        return
    temporary = path.with_name(path.name + ".tmp")
    temporary.write_text(content, encoding="utf-8")
    temporary.replace(path)


def digest(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def connect(output):
    output.mkdir(parents=True, exist_ok=True)
    db = sqlite3.connect(output / "queue.sqlite", timeout=30)
    db.row_factory = sqlite3.Row
    db.execute("PRAGMA journal_mode=WAL")
    db.executescript("""
        CREATE TABLE IF NOT EXISTS attachments (
            id TEXT PRIMARY KEY, sha TEXT, metadata TEXT NOT NULL,
            active INTEGER NOT NULL DEFAULT 1);
        CREATE TABLE IF NOT EXISTS documents (
            sha TEXT PRIMARY KEY, source TEXT NOT NULL, bytes INTEGER NOT NULL,
            pages INTEGER, status TEXT NOT NULL DEFAULT 'pending',
            attempts INTEGER NOT NULL DEFAULT 0, error TEXT,
            updated TEXT, seconds REAL, active INTEGER NOT NULL DEFAULT 1);
        CREATE TABLE IF NOT EXISTS settings (key TEXT PRIMARY KEY, value TEXT);
    """)
    return db


def api_get(route, **query):
    url = API + route + ("?" + urllib.parse.urlencode(query) if query else "")
    with OPENER.open(url, timeout=60) as response:
        return json.load(response), dict(response.headers)


def all_pages(route):
    result = []
    version = None
    total = None
    while total is None or len(result) < total:
        rows, headers = api_get(route, limit=100, start=len(result))
        current = headers.get("Last-Modified-Version")
        if version is not None and current != version:
            raise RuntimeError("Zotero 正在变化，请等整理完成后重建清单")
        version = current
        total = int(headers["Total-Results"])
        if not rows and len(result) < total:
            raise RuntimeError("Zotero 返回的分页不完整")
        result.extend(rows)
        if len(result) % 1000 == 0:
            print(f"读取 {route}: {len(result)}/{total}", flush=True)
    return result, version


def collection_paths(rows):
    mapping = {x["key"]: x["data"] for x in rows}

    def path(key, visited=None):
        visited = set() if visited is None else visited
        if key in visited:
            raise RuntimeError("Zotero 分类包含循环")
        visited.add(key)
        record = mapping.get(key)
        if record is None:
            return "[未知分类] " + key
        parent = record.get("parentCollection")
        return (path(parent, visited) + " / " if parent else "") + record["name"]

    return {key: path(key) for key in mapping}


def local_path(record, data_dir):
    href = record.get("links", {}).get("enclosure", {}).get("href", "")
    parsed = urllib.parse.urlsplit(href)
    if parsed.scheme == "file":
        value = urllib.request.url2pathname(parsed.path)
        if parsed.netloc and parsed.netloc != "localhost":
            value = "//" + parsed.netloc + value
        return Path(value)
    data = record["data"]
    value = data.get("path", "")
    if value.startswith("storage:"):
        return data_dir / "storage" / record["key"] / value[8:]
    if value and Path(value).is_absolute():
        return Path(value)
    if data.get("filename") and data.get("linkMode") in ("imported_file", "imported_url"):
        return data_dir / "storage" / record["key"] / data["filename"]
    return None


def inventory(output, data_dir):
    """Snapshot metadata first, then hash original PDFs. Never modify Zotero."""
    groups, _ = api_get("/users/0/groups", limit=100)
    libraries = [("/users/0", "我的文库")]
    libraries.extend((f"/groups/{g['id']}", g["data"]["name"]) for g in groups)
    snapshots = []
    records = []
    references_without_pdf = []
    for route, name in libraries:
        items, version = all_pages(route + "/items")
        collections, collection_version = all_pages(route + "/collections")
        # Group libraries without collections can legitimately return version 0.
        if collection_version != version:
            raise RuntimeError(f"分类与文献版本不同: {name}")
        parents = {item["key"]: item for item in items}
        paths = collection_paths(collections)
        pdf_parents = set()
        for item in items:
            data = item["data"]
            if data.get("itemType") != "attachment":
                continue
            path = local_path(item, data_dir)
            if data.get("contentType") != "application/pdf" and not (path and path.suffix.lower() == ".pdf"):
                continue
            parent = parents.get(data.get("parentItem"), item)
            parent_data = parent["data"]
            if data.get("parentItem"):
                pdf_parents.add(data["parentItem"])
            keys = list(dict.fromkeys(parent_data.get("collections", []) + data.get("collections", [])))
            records.append({
                "id": route + "/" + item["key"], "library": name,
                "library_route": route, "library_version": version,
                "attachment_key": item["key"], "parent_key": data.get("parentItem"),
                "title": parent_data.get("title") or data.get("title") or item["key"],
                "doi": parent_data.get("DOI", ""), "date": parent_data.get("date", ""),
                "creators": parent_data.get("creators", []), "rights": parent_data.get("rights", ""),
                "collections": [{"key": key, "path": paths.get(key, key)} for key in keys],
                "source": str(path) if path else None,
                "attachment_data": data, "parent_data": parent_data,
                "sha256": None, "problem": None,
            })
        for item in items:
            data = item["data"]
            if data.get("itemType") not in ("attachment", "note", "annotation") and item["key"] not in pdf_parents:
                references_without_pdf.append({"library": name, "key": item["key"], "title": data.get("title", ""), "doi": data.get("DOI", "")})
        snapshots.append({"route": route, "name": name, "version": version,
                          "items": len(items), "collections": len(collections)})
    # Refuse mixed metadata if another assistant changed the library while fetching it.
    for snapshot in snapshots:
        _, headers = api_get(snapshot["route"] + "/items", limit=1)
        if headers.get("Last-Modified-Version") != snapshot["version"]:
            raise RuntimeError("Zotero 在盘点中发生变更；此次清单未写入，请稍后重试")
    documents = {}
    for index, record in enumerate(records, 1):
        path = Path(record["source"]) if record["source"] else None
        try:
            if path is None or not path.is_file():
                raise FileNotFoundError(str(path) if path else "没有本地 PDF")
            before = path.stat()
            sha = digest(path)
            after = path.stat()
            if (before.st_size, before.st_mtime_ns) != (after.st_size, after.st_mtime_ns):
                raise RuntimeError("PDF 在读取时发生变化")
            with path.open("rb") as stream:
                if b"%PDF-" not in stream.read(1024):
                    raise ValueError("不是有效的 PDF 文件头")
            record["sha256"] = sha
            record["bytes"] = before.st_size
            documents.setdefault(sha, (str(path), before.st_size))
        except (OSError, ValueError, RuntimeError) as error:
            record["problem"] = str(error)
        if index % 100 == 0:
            print(f"盘点 {index}/{len(records)}，唯一 PDF {len(documents)}", flush=True)
    db = connect(output)
    with db:
        db.execute("UPDATE attachments SET active=0")
        db.execute("UPDATE documents SET active=0")
        for record in records:
            db.execute("INSERT INTO attachments VALUES (?,?,?,1) ON CONFLICT(id) DO UPDATE SET sha=excluded.sha,metadata=excluded.metadata,active=1",
                       (record["id"], record["sha256"], json.dumps(record, ensure_ascii=False)))
        for sha, (source, size) in documents.items():
            db.execute("INSERT INTO documents(sha,source,bytes,updated) VALUES(?,?,?,?) ON CONFLICT(sha) DO UPDATE SET source=excluded.source,bytes=excluded.bytes,active=1",
                       (sha, source, size, now()))
        db.execute("INSERT OR REPLACE INTO settings VALUES('inventory',?)",
                   (json.dumps({"created": now(), "libraries": snapshots}, ensure_ascii=False),))
    db.close()
    write_json(output / "inventory.json", {"created": now(), "libraries": snapshots,
               "pdf_attachments": len(records), "unique_local_pdfs": len(documents),
               "references_without_pdf": references_without_pdf,
               "missing_or_invalid": [r for r in records if r["problem"]]})
    export(output)
    print(json.dumps(status(output), ensure_ascii=False), flush=True)


def document_dir(output, sha):
    return output / "documents" / sha[:2] / sha


def validate_result(folder, expected_pages=None):
    markdown = (folder / "markdown.md").read_text(encoding="utf-8")
    if not markdown.strip():
        raise ValueError("Markdown 为空")
    structured = json.loads((folder / "structured_content.json").read_text(encoding="utf-8"))
    json.loads((folder / "middle_json.json").read_text(encoding="utf-8"))
    pages = structured["pages"]
    indices = [p["page_idx"] for p in pages]
    if expected_pages is not None and sorted(indices) != list(range(expected_pages)):
        raise ValueError(f"页码不完整: 预期 {expected_pages}，实际 {indices[:20]} (共 {len(indices)})")
    assets = []
    for page in pages:
        for block in page.get("blocks", []):
            source = block.get("image_source")
            if not source:
                continue
            asset = (folder / source).resolve()
            if not asset.is_relative_to(folder.resolve()) or not asset.is_file() or asset.stat().st_size == 0:
                raise ValueError(f"图表资源缺失或路径非法: {source}")
            assets.append({"page_index": page["page_idx"], "page_number": page["page_idx"] + 1,
                           "kind": block["type"], "bbox": block.get("bbox"), "file": source,
                           "captions": block.get("captions", []), "footnotes": block.get("footnotes", []),
                           "content": block.get("content", "")})
    # The parser emits local Markdown image links as well as HTML table content.
    for source in re.findall(r"!\[[^\]]*\]\(([^)]+)\)", markdown):
        source = source.strip().strip("<>")
        if not urllib.parse.urlsplit(source).scheme and not (folder / urllib.parse.unquote(source)).is_file():
            raise ValueError(f"Markdown 引用的图片不存在: {source}")
    warnings = []
    if len(markdown.strip()) / max(len(pages), 1) < 100:
        warnings.append("每页平均字符偏少，需人工复核是否为图册、空白页或漏识别")
    return {"pages": len(pages), "characters": len(markdown), "assets": assets,
            "warnings": warnings, "automated_integrity_check": "passed",
            "semantic_accuracy": "not_manually_reviewed", "checked": now()}


def status(output):
    db = connect(output)
    counts = dict(db.execute("SELECT status,count(*) FROM documents WHERE active=1 GROUP BY status").fetchall())
    attachments = db.execute("SELECT count(*),sum(sha IS NULL) FROM attachments WHERE active=1").fetchone()
    total_bytes, = db.execute("SELECT coalesce(sum(bytes),0) FROM documents WHERE active=1").fetchone()
    progress = {"updated": now(), "pdf_attachments": attachments[0], "unavailable": attachments[1] or 0,
                "unique_local_pdfs": sum(counts.values()), "source_bytes": total_bytes, "states": counts}
    recent = db.execute("SELECT sha,source,status,error,updated FROM documents WHERE active=1 AND status!='pending' ORDER BY updated DESC LIMIT 5").fetchall()
    progress["recent"] = [dict(r) for r in recent]
    db.close()
    return progress


def export(output):
    db = connect(output)
    rows = db.execute("SELECT a.sha,a.metadata,d.status FROM attachments a LEFT JOIN documents d ON a.sha=d.sha WHERE a.active=1 ORDER BY a.id").fetchall()
    grouped = defaultdict(list)
    index = ["# Zotero 全库文献语料", "", "按 PDF 内容去重；原 Zotero 文献、分类与附件均保留。", ""]
    with (output / "catalog.jsonl.tmp").open("w", encoding="utf-8") as stream:
        for row in rows:
            record = json.loads(row["metadata"])
            record["status"] = row["status"] or "unavailable"
            folder = document_dir(output, row["sha"]) if row["sha"] else None
            record["markdown"] = (folder / "markdown.md").relative_to(output).as_posix() if row["status"] == "done" else None
            stream.write(json.dumps(record, ensure_ascii=False) + "\n")
            if folder:
                grouped[row["sha"]].append(record)
            categories = record["collections"] or [{"path": "未分类"}]
            for category in categories:
                title = record["title"].replace("\n", " ").replace("[", "\\[").replace("]", "\\]")
                label = f"[{title}]({record['markdown']})" if record["markdown"] else title
                index.append(f"- {record['library']} / {category['path']} · {label} · `{record['status']}`")
    (output / "catalog.jsonl.tmp").replace(output / "catalog.jsonl")
    (output / "索引.md.tmp").write_text("\n".join(index) + "\n", encoding="utf-8")
    (output / "索引.md.tmp").replace(output / "索引.md")
    for sha, records in grouped.items():
        folder = document_dir(output, sha)
        if folder.is_dir():
            write_json(folder / "zotero.json", {"sha256": sha, "references": records})
    db.close()
    write_json(output / "progress.json", status(output))


def run(output, limit, max_attempts, timeout, only_sha=None):
    from filelock import FileLock
    from pypdf import PdfReader

    # Same lock is used by standalone conversions; exactly one model task at a time.
    with FileLock(str(output / "batch.lock"), timeout=0):
        db = connect(output)
        with db:
            db.execute("UPDATE documents SET status='pending',updated=? WHERE status='running'", (now(),))
        processed = 0
        (output / "logs").mkdir(exist_ok=True)
        try:
            while not (output / "STOP").exists() and (not limit or processed < limit):
                if shutil.disk_usage(output).free < 20 * 1024**3:
                    print("磁盘剩余空间不足 20 GB，已暂停；清理空间后可 resume", flush=True)
                    break
                row = db.execute("SELECT * FROM documents WHERE active=1 AND status IN ('pending','failed') AND attempts<? AND (? IS NULL OR sha=?) ORDER BY attempts,bytes,sha LIMIT 1", (max_attempts, only_sha, only_sha)).fetchone()
                if row is None:
                    break
                sha = row["sha"]
                folder = document_dir(output, sha)
                start = time.monotonic()
                with db:
                    db.execute("UPDATE documents SET status='running',error=NULL,updated=? WHERE sha=?", (now(), sha))
                write_json(output / "progress.json", status(output))
                process = None
                attempt = row["attempts"] + 1
                try:
                    source = Path(row["source"])
                    if not source.is_file() or digest(source) != sha:
                        # The source may have been moved while the queue was paused.
                        candidates = db.execute("SELECT metadata FROM attachments WHERE active=1 AND sha=?", (sha,))
                        source = next((p for r in candidates if (p := Path(json.loads(r[0])["source"])).is_file() and digest(p) == sha), None)
                        if source is None:
                            raise RuntimeError("PDF 已变化或消失，需要重新盘点")
                    with source.open("rb") as stream:
                        pdf = PdfReader(stream, strict=False)
                        if pdf.is_encrypted and not pdf.decrypt(""):
                            raise ValueError("PDF 有密码保护")
                        pages = len(pdf.pages)
                    if pages == 0:
                        raise ValueError("PDF 没有页面")
                    with db:
                        db.execute("UPDATE documents SET pages=?,attempts=? WHERE sha=?", (pages, attempt, sha))
                    # A completed folder from an interrupted state update is adopted only after validation.
                    if not folder.exists():
                        flags = subprocess.CREATE_NO_WINDOW | subprocess.BELOW_NORMAL_PRIORITY_CLASS if os.name == "nt" else 0
                        command = [str(PYTHON), str(Path(__file__).with_name("convert.py")), str(source),
                                   "--worker", "--output", str(folder), "--tier", "standard"]
                        print(f"解析 {sha[:12]} · {pages} 页 · {source.name}", flush=True)
                        with (output / "logs" / (sha + f"-{attempt}.log")).open("w", encoding="utf-8") as log:
                            process = subprocess.Popen(command, env=environment(), creationflags=flags,
                                                       stdout=log, stderr=subprocess.STDOUT)
                            code = process.wait(timeout=timeout)
                        if code:
                            raise RuntimeError(f"MinerU 退出码 {code}，详见 logs/{sha}-{attempt}.log")
                    quality = validate_result(folder, pages)
                    if digest(source) != sha:
                        raise ValueError("解析期间源 PDF 变化，结果未标记完成")
                    write_json(folder / "quality.json", quality)
                    write_json(folder / "assets.json", {"sha256": sha, "assets": quality.pop("assets")})
                    with db:
                        db.execute("UPDATE documents SET status='done',error=NULL,updated=?,seconds=? WHERE sha=?", (now(), time.monotonic()-start, sha))
                    print(f"完成 {sha[:12]} · {pages} 页", flush=True)
                except Exception as error:
                    if process and process.poll() is None:
                        process.terminate()
                        process.wait(timeout=30)
                    if folder.exists():
                        # Preserve rejected output for inspection; allow a clean retry.
                        rejected = output / "rejected" / (sha + f"-{time.time_ns()}")
                        rejected.parent.mkdir(parents=True, exist_ok=True)
                        folder.replace(rejected)
                    with db:
                        db.execute("UPDATE documents SET status='failed',attempts=?,error=?,updated=?,seconds=? WHERE sha=?", (attempt, str(error), now(), time.monotonic()-start, sha))
                    print(f"失败 {sha[:12]} · {error}", flush=True)
                finally:
                    if process and process.poll() is None:
                        process.terminate()
                        process.wait(timeout=30)
                processed += 1
                write_json(output / "progress.json", status(output))
                if processed % 10 == 0:
                    export(output)
                time.sleep(2)
        finally:
            db.close()
            export(output)
        print(json.dumps(status(output), ensure_ascii=False), flush=True)


def main():
    parser = argparse.ArgumentParser(description="Zotero 全库 PDF → Markdown，可中断续跑")
    parser.add_argument("action", choices=["inventory", "run", "status", "export", "stop", "resume"])
    parser.add_argument("--output", type=Path, default=DEFAULT_OUTPUT)
    parser.add_argument("--data-dir", type=Path, default=Path.home()/"Zotero")
    parser.add_argument("--limit", type=int, default=0)
    parser.add_argument("--max-attempts", type=int, default=2)
    parser.add_argument("--timeout", type=int, default=10800)
    parser.add_argument("--sha", help="只解析指定 SHA256 的一篇文献，用于抽检")
    args = parser.parse_args()
    output = args.output.resolve()
    output.mkdir(parents=True, exist_ok=True)
    if args.action == "inventory":
        from filelock import FileLock
        with FileLock(str(output / "batch.lock"), timeout=0):
            inventory(output, args.data_dir)
    elif args.action == "stop":
        (output / "STOP").touch()
        print("已请求暂停；当前 PDF 结束后停止")
    elif args.action in ("run", "resume"):
        if args.action == "resume":
            (output / "STOP").unlink(missing_ok=True)
        run(output, args.limit, args.max_attempts, args.timeout, args.sha)
    elif args.action == "export":
        export(output)
    else:
        print(json.dumps(status(output), ensure_ascii=False, indent=2))


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    try:
        main()
    except KeyboardInterrupt:
        print("已停止，可运行 resume 继续", flush=True)
        sys.exit(130)

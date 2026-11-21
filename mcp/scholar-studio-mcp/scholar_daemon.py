#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Junzan Scholar Studio - High-Speed Local Academic Daemon (Port 18319)
=====================================================================
Provides <15ms PDF page rendering, interactive paragraph bounding-box extraction,
300-DPI rectangular region cropping + Multimodal Vision OCR (LaTeX formula / 3-line table),
instant paragraph translation, per-page bilingual caching, and automatic page-level
reading progress persistence.
"""

import os
import sys
import re
import json
import time
import base64
import urllib.parse
import urllib.request
from pathlib import Path
from datetime import datetime
from http.server import ThreadingHTTPServer, BaseHTTPRequestHandler
from typing import Dict, Any, List, Optional

if sys.platform == "win32":
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
        sys.stderr.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass

CURRENT_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(CURRENT_DIR))

import pymupdf as fitz
from journal_ranks import lookup_journal_rank
from scholar_engine import (
    CLIPROXY_BASE_URL,
    CLIPROXY_API_KEY,
    CLIPROXY_DEFAULT_MODEL,
    ensure_cliproxy_running,
    call_llm,
    ensure_project_literature,
    load_tracker_items,
    save_tracker_items,
    ingest_local_pdf,
    ingest_searched_paper,
    search_literature,
    translate_pdf_document,
    ocr_and_extract_pdf,
    convert_to_journal_word,
    audit_or_extract_word
)

DAEMON_PORT = 18319

# In-memory cache for open PDF documents & translated pages
PDF_CACHE: Dict[str, Any] = {}
PAGE_TRANSLATION_CACHE: Dict[str, str] = {}


def call_vision_llm(image_bytes: bytes, prompt: str, model: str = "gemini-3-flash") -> str:
    """Sends a cropped PNG image to CLI Proxy API (8317) multimodal Vision model."""
    ensure_cliproxy_running()
    b64 = base64.b64encode(image_bytes).decode("ascii")
    url = f"{CLIPROXY_BASE_URL.rstrip('/')}/chat/completions"

    for m in [model, "gemini-3-flash", "gemini-3.8-flash-high", "claude-sonnet-5-5-high"]:
        try:
            payload = {
                "model": m,
                "messages": [
                    {
                        "role": "user",
                        "content": [
                            {"type": "text", "text": prompt},
                            {"type": "image_url", "image_url": {"url": f"data:image/png;base64,{b64}"}}
                        ]
                    }
                ],
                "temperature": 0.1,
                "max_tokens": 2048
            }
            req = urllib.request.Request(
                url,
                data=json.dumps(payload).encode("utf-8"),
                headers={
                    "Content-Type": "application/json",
                    "Authorization": f"Bearer {CLIPROXY_API_KEY}"
                },
                method="POST"
            )
            opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))
            with opener.open(req, timeout=45) as resp:
                data = json.loads(resp.read().decode("utf-8"))
                choices = data.get("choices", [])
                if choices:
                    return choices[0].get("message", {}).get("content", "").strip()
        except Exception:
            continue
    raise RuntimeError("多模态框选 OCR 识别失败，请检查 8317 网关。")


def get_pdf_info_and_auto_ingest(pdf_path_str: str, project_dir: Optional[str] = None) -> Dict[str, Any]:
    """Opens PDF, ensures it is registered in project tracker, returns total pages, last read page, and rank badge."""
    pdf_path = Path(pdf_path_str).resolve()
    if not pdf_path.exists():
        raise FileNotFoundError(f"PDF 不存在: {pdf_path}")

    proj_root = project_dir or str(pdf_path.parent)
    paths = ensure_project_literature(proj_root)

    doc = fitz.open(str(pdf_path))
    total_pages = len(doc)
    doc.close()

    items = load_tracker_items(str(paths["project_root"]))
    matched = next(
        (x for x in items if Path(x.get("pdf_path", "")).resolve() == pdf_path or x.get("pdf_name") == pdf_path.name or Path(x.get("pdf_name", "")).stem == pdf_path.stem),
        None
    )

    if not matched:
        ing = ingest_local_pdf(str(pdf_path), str(paths["project_root"]), rename_standard=False)
        matched = ing["paper"]
        items = load_tracker_items(str(paths["project_root"]))

    last_page = int(matched.get("last_page", 1) or 1)
    max_page = int(matched.get("max_page", last_page) or last_page)
    last_page = max(1, min(total_pages, last_page))

    # Load existing markdown notes for this PDF
    note_file = paths["ocr_dir"] / f"{pdf_path.stem}_notes.md"
    if not note_file.exists():
        note_file.write_text(
            f"# 📝 阅读笔记：{matched.get('title', pdf_path.stem)}\n\n"
            f"- **期刊与分区**：{matched.get('journal', '')} (`{matched.get('rank_badge', '')}`)\n"
            f"- **引用标签**：`\\cite{{{matched.get('bib_key', '')}}}`\n\n---\n\n",
            encoding="utf-8"
        )
    notes_md = note_file.read_text(encoding="utf-8", errors="replace")

    return {
        "status": "success",
        "pdf_path": str(pdf_path),
        "project_root": str(paths["project_root"]),
        "total_pages": total_pages,
        "last_page": last_page,
        "max_page": max_page,
        "paper": matched,
        "notes_md": notes_md,
        "note_file": str(note_file)
    }


def render_pdf_page_with_blocks(
    pdf_path_str: str,
    page_num: int,
    dpi: int = 160,
    project_dir: Optional[str] = None
) -> Dict[str, Any]:
    """
    Renders a single PDF page to base64 PNG + extracts paragraph bounding boxes (normalized 0..1 coordinates)
    AND automatically updates the reading progress in `reading_tracker.json` & `reading_tracker.md`!
    """
    pdf_path = Path(pdf_path_str).resolve()
    doc = fitz.open(str(pdf_path))
    total_pages = len(doc)
    p_idx = max(0, min(total_pages - 1, int(page_num) - 1))
    page = doc[p_idx]

    rect = page.rect
    pw, ph = float(rect.width), float(rect.height)

    pix = page.get_pixmap(dpi=dpi, alpha=False)
    img_b64 = base64.b64encode(pix.tobytes("png")).decode("ascii")

    # Extract clean text blocks with normalized coordinates (x0, y0, x1, y1 in 0..1)
    raw_blocks = page.get_text("blocks")
    blocks = []
    full_page_text_parts = []
    for b in raw_blocks:
        # b = (x0, y0, x1, y1, text, block_no, block_type)
        if len(b) >= 7 and b[6] == 0:  # text block
            txt = re.sub(r"-\n([a-z])", r"\1", b[4]).strip()
            txt = re.sub(r"\s+", " ", txt)
            if len(txt) >= 8:
                blocks.append({
                    "x": round(b[0] / pw, 4),
                    "y": round(b[1] / ph, 4),
                    "w": round((b[2] - b[0]) / pw, 4),
                    "h": round((b[3] - b[1]) / ph, 4),
                    "text": txt
                })
                full_page_text_parts.append(txt)
    doc.close()

    # Auto-update reading progress based on current page & max page reached!
    proj_root = project_dir or str(pdf_path.parent)
    paths = ensure_project_literature(proj_root)
    items = load_tracker_items(str(paths["project_root"]))
    current_prog = round(((p_idx + 1) / max(1, total_pages)) * 100)
    saved_prog = current_prog

    for item in items:
        if Path(item.get("pdf_path", "")).resolve() == pdf_path or Path(item.get("pdf_name", "")).stem == pdf_path.stem:
            prev_max_page = int(item.get("max_page", 1) or 1)
            new_max_page = max(prev_max_page, p_idx + 1)
            item["last_page"] = p_idx + 1
            item["max_page"] = new_max_page
            item["total_pages"] = total_pages
            calc_prog = round((new_max_page / max(1, total_pages)) * 100)
            item["progress"] = max(int(item.get("progress", 0)), calc_prog)
            saved_prog = item["progress"]
            if item["progress"] >= 95:
                item["status"] = "done"
            elif item["progress"] >= 50:
                item["status"] = "deep"
            else:
                item["status"] = "reading"
            item["updated_at"] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            break
    save_tracker_items(str(paths["project_root"]), items)

    cache_key = f"{pdf_path}::p{p_idx + 1}"
    cached_page_zh = PAGE_TRANSLATION_CACHE.get(cache_key, "")

    return {
        "status": "success",
        "page": p_idx + 1,
        "total_pages": total_pages,
        "width": pix.width,
        "height": pix.height,
        "img_b64": img_b64,
        "blocks": blocks,
        "page_text": "\n\n".join(full_page_text_parts),
        "cached_page_zh": cached_page_zh,
        "auto_progress": saved_prog
    }


def crop_region_and_ocr(
    pdf_path_str: str,
    page_num: int,
    x: float,
    y: float,
    w: float,
    h: float,
    task: str = "auto"
) -> Dict[str, Any]:
    """
    Crops a normalized rectangle (x, y, w, h in 0..1) from `page_num` at 300 DPI,
    and runs Multimodal Vision OCR via CLI Proxy API (8317).
    """
    pdf_path = Path(pdf_path_str).resolve()
    doc = fitz.open(str(pdf_path))
    p_idx = max(0, min(len(doc) - 1, int(page_num) - 1))
    page = doc[p_idx]
    rect = page.rect
    pw, ph = float(rect.width), float(rect.height)

    clip_rect = fitz.Rect(
        max(0.0, x * pw),
        max(0.0, y * ph),
        min(pw, (x + w) * pw),
        min(ph, (y + h) * ph)
    )
    pix = page.get_pixmap(dpi=300, clip=clip_rect, alpha=False)
    png_bytes = pix.tobytes("png")
    crop_b64 = base64.b64encode(png_bytes).decode("ascii")
    doc.close()

    prompt = (
        "请精准识别这张论文局部截图中的内容：\n"
        "1. 如果是【数学公式】：请输出对应的标准 LaTeX 公式代码（同时提供 `$$...$$` 块级公式代码，并简要解释公式中各物理量/符号的含义）。\n"
        "2. 如果是【数据表格】：请将其完整还原为标准的 Markdown 表格，并用中文简要总结表中的关键实验对比结论。\n"
        "3. 如果是【论文配图/架构图/曲线图】：请用中文详细解读图中的结构、坐标轴含义与核心实验规律。\n"
        "4. 如果是【正文段落】：请输出英文原文并提供地道学术中文翻译。"
    )
    ocr_result = call_vision_llm(png_bytes, prompt)
    return {
        "status": "success",
        "crop_b64": crop_b64,
        "ocr_markdown": ocr_result
    }


class ScholarDaemonHandler(BaseHTTPRequestHandler):
    def log_message(self, format: str, *args: Any) -> None:
        pass  # Keep console clean

    def _send_json(self, data: Dict[str, Any], code: int = 200) -> None:
        raw = json.dumps(data, ensure_ascii=False).encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")
        self.send_header("Content-Length", str(len(raw)))
        self.end_headers()
        self.wfile.write(raw)

    def do_OPTIONS(self) -> None:
        self._send_json({"status": "ok"})

    def do_GET(self) -> None:
        parsed = urllib.parse.urlparse(self.path)
        if parsed.path == "/health":
            self._send_json({"status": "ok", "service": "junzan-scholar-daemon", "port": DAEMON_PORT})
            return
        self._send_json({"status": "error", "message": "Not found"}, 404)

    def do_POST(self) -> None:
        length = int(self.headers.get("Content-Length", 0))
        body = json.loads(self.rfile.read(length).decode("utf-8")) if length > 0 else {}
        path = urllib.parse.urlparse(self.path).path

        try:
            if path == "/api/pdf/open":
                res = get_pdf_info_and_auto_ingest(body["pdf_path"], body.get("project_dir"))
                self._send_json(res)

            elif path == "/api/pdf/page":
                res = render_pdf_page_with_blocks(
                    body["pdf_path"],
                    int(body.get("page", 1)),
                    int(body.get("dpi", 150)),
                    body.get("project_dir")
                )
                self._send_json(res)

            elif path == "/api/pdf/translate-snippet":
                text = (body.get("text") or "").strip()
                bib_key = body.get("bib_key") or "Paper"
                prompt = (
                    "请对以下论文选中段落进行学术伴读解析（使用紧凑的 Markdown 格式）：\n"
                    "1. **🇨🇳 学术精译**：精准、流畅的中文学术翻译（保留公式 $...$ 与专有名词缩写）。\n"
                    "2. **💡 核心要点 / 术语解析**：用 1~2 句话提炼这段话的核心物理/工程/算法含义。\n"
                    f"3. **✍️ 论文引用改写句**：提供一句可直接用于你论文 Introduction/Related Work 的英文转述句及中文对照，末尾带上 `\\cite{{{bib_key}}}`。\n\n"
                    f"原文段落：\n{text}"
                )
                ans = call_llm(prompt, system_prompt="你是顶刊学术伴读与写作专家。")
                self._send_json({"status": "success", "translation": ans})

            elif path == "/api/pdf/translate-page":
                pdf_p = str(Path(body["pdf_path"]).resolve())
                pno = int(body.get("page", 1))
                page_text = (body.get("page_text") or "").strip()
                cache_key = f"{pdf_p}::p{pno}"
                if cache_key in PAGE_TRANSLATION_CACHE and not body.get("force"):
                    self._send_json({"status": "success", "page_zh": PAGE_TRANSLATION_CACHE[cache_key]})
                    return
                prompt = (
                    f"请将本页（第 {pno} 页）的英文学术论文内容完整翻译为结构清晰的中文 Markdown。\n"
                    "要求：\n"
                    "- 按原有段落逻辑分段，小标题使用加粗；\n"
                    "- 严格保留所有数学公式（$...$ 或 $$...$$）、图表编号（Fig. X, Table Y）与参考文献标记；\n"
                    "- 只输出中文译文，不要多余开场白：\n\n"
                    f"{page_text[:4500]}"
                )
                zh = call_llm(prompt, system_prompt="你是顶刊学术论文译者。")
                PAGE_TRANSLATION_CACHE[cache_key] = zh
                self._send_json({"status": "success", "page_zh": zh})

            elif path == "/api/pdf/crop-ocr":
                res = crop_region_and_ocr(
                    body["pdf_path"],
                    int(body.get("page", 1)),
                    float(body["x"]),
                    float(body["y"]),
                    float(body["w"]),
                    float(body["h"])
                )
                self._send_json(res)

            elif path == "/api/pdf/ask":
                question = body.get("question", "")
                context_text = body.get("context_text", "")
                title = body.get("title", "")
                prompt = (
                    f"正在精读论文：《{title}》\n"
                    f"当前上下文内容：\n{context_text[:5000]}\n\n"
                    f"用户问题：{question}\n"
                    "请结合论文内容给出严谨、结构化的中文解答（保留关键公式与指标数据）。"
                )
                ans = call_llm(prompt)
                self._send_json({"status": "success", "answer": ans})

            elif path == "/api/pdf/save-notes":
                note_file = Path(body["note_file"])
                notes_md = body.get("notes_md", "")
                note_file.parent.mkdir(parents=True, exist_ok=True)
                note_file.write_text(notes_md, encoding="utf-8")
                # Also update summary note in tracker
                proj_dir = body.get("project_dir")
                bib_key = body.get("bib_key")
                tldr = body.get("tldr")
                if proj_dir and bib_key and tldr:
                    items = load_tracker_items(proj_dir)
                    for it in items:
                        if it.get("bib_key") == bib_key:
                            it["notes"] = tldr
                            break
                    save_tracker_items(proj_dir, items)
                self._send_json({"status": "success"})

            elif path == "/api/workbench/list":
                proj_dir = body.get("project_dir")
                paths = ensure_project_literature(proj_dir)
                # Auto-discover any unindexed PDFs in literature/pdfs/
                items = load_tracker_items(proj_dir)
                known_names = {x.get("pdf_name") for x in items if x.get("pdf_name")}
                for pdf_f in paths["pdfs_dir"].glob("*.pdf"):
                    if pdf_f.name not in known_names:
                        try:
                            ingest_local_pdf(str(pdf_f), proj_dir, rename_standard=False)
                        except Exception:
                            pass
                items = load_tracker_items(proj_dir)
                self._send_json({
                    "status": "success",
                    "project_root": str(paths["project_root"]),
                    "project_name": paths["project_root"].name,
                    "items": items,
                    "tracker_md": str(paths["tracker_md"]),
                    "bib_file": str(paths["bib_file"])
                })

            elif path == "/api/workbench/search":
                res = search_literature(
                    query=body["query"],
                    limit=int(body.get("limit", 15)),
                    year_from=body.get("year_from"),
                    only_top_or_q1=bool(body.get("only_top", False))
                )
                self._send_json({"status": "success", "results": res})

            elif path == "/api/workbench/ingest":
                res = ingest_searched_paper(body["paper"], body["project_dir"])
                self._send_json(res)

            elif path == "/api/scholar/to-word":
                res = convert_to_journal_word(
                    body["source"],
                    body.get("template", "elsevier"),
                    body.get("bib"),
                    body.get("output")
                )
                self._send_json(res)

            elif path == "/api/scholar/word-tool":
                res = audit_or_extract_word(body["docx"], body.get("action", "audit"))
                self._send_json(res)

            elif path == "/api/scholar/ocr-pdf":
                res = ocr_and_extract_pdf(body["pdf_path"], body.get("project_dir"), body.get("engine", "auto"))
                self._send_json(res)

            elif path == "/api/scholar/translate-pdf":
                res = translate_pdf_document(body["pdf_path"], body.get("project_dir"), body.get("mode", "auto"))
                self._send_json(res)

            else:
                self._send_json({"status": "error", "message": f"Unknown endpoint {path}"}, 404)
        except Exception as e:
            self._send_json({"status": "error", "message": str(e)}, 500)


def main():
    ensure_cliproxy_running()
    server = ThreadingHTTPServer(("127.0.0.1", DAEMON_PORT), ScholarDaemonHandler)
    print(f"🚀 Junzan Scholar Daemon running on http://127.0.0.1:{DAEMON_PORT}", flush=True)
    server.serve_forever()


if __name__ == "__main__":
    main()

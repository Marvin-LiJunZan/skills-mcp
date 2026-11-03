#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Junzan Scholar Studio - Unified Academic Engine (CLI + API + MCP Core)
======================================================================
Integrates:
1. CLI Proxy API Gateway (http://127.0.0.1:8317/v1, key: sk-unified-proxy)
2. Literature Search (Web of Science / OpenAlex / Crossref / arXiv) + CAS Partition (中科院分区/JCR/IF/CCF)
3. Project-Local Literature Workspace (literature/pdfs, translated, ocr_notes, references.bib, reading_tracker.md)
4. Right-Click PDF Bilingual Translation (PDF2zh + Fast Parallel LLM Bilingual Reader)
5. Right-Click PDF Deep OCR, Formula & Experimental Table Extraction (MinerU / Docling / PyMuPDF)
6. Office Full Compatibility (LaTeX/Markdown <-> Journal Word .docx with CSL & Templates, Compliance Audit)
"""

import os
import sys
import re
import json
import time
import shutil
import socket
import argparse
import subprocess
import urllib.parse
import urllib.request
from pathlib import Path
from datetime import datetime
from concurrent.futures import ThreadPoolExecutor
from typing import List, Dict, Any, Optional, Tuple

if sys.platform == "win32":
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
        sys.stderr.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass

CURRENT_DIR = Path(__file__).resolve().parent
SKILLS_MCP_ROOT = CURRENT_DIR.parent.parent
sys.path.insert(0, str(CURRENT_DIR))

from journal_ranks import lookup_journal_rank, format_rank_badge

# CLI Proxy API Configuration
CLIPROXY_BASE_URL = os.environ.get("CLIPROXY_BASE_URL", "http://127.0.0.1:8317/v1")
CLIPROXY_API_KEY = os.environ.get("CLIPROXY_API_KEY", "")
CLIPROXY_DEFAULT_MODEL = os.environ.get("CLIPROXY_MODEL", "gemini-3-flash")

PYTHON_EXE = str(SKILLS_MCP_ROOT / "python" / "miniconda3" / "python.exe")
if not os.path.exists(PYTHON_EXE):
    PYTHON_EXE = sys.executable

TYPORA_PANDOC = r"C:\Program Files\Typora\pandoc-3.7.0.2"
if os.path.exists(TYPORA_PANDOC) and TYPORA_PANDOC not in os.environ.get("PATH", ""):
    os.environ["PATH"] = TYPORA_PANDOC + os.pathsep + os.environ.get("PATH", "")


# ==============================================================================
# 1. CLI Proxy API (8317) Auto-Starter & LLM Client
# ==============================================================================

def is_port_open(port: int, host: str = "127.0.0.1") -> bool:
    try:
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
            s.settimeout(0.5)
            return s.connect_ex((host, port)) == 0
    except Exception:
        return False


def ensure_cliproxy_running() -> bool:
    """Checks if CLI Proxy API (port 8317) is alive; if not, launches it automatically."""
    if is_port_open(8317):
        return True

    exe_path = SKILLS_MCP_ROOT / "tools" / "cliproxyapi" / "cli-proxy-api.exe"
    cfg_path = SKILLS_MCP_ROOT / "tools" / "cliproxyapi" / "config.yaml"
    if exe_path.exists() and cfg_path.exists():
        try:
            flags = subprocess.CREATE_NO_WINDOW if os.name == "nt" else 0
            subprocess.Popen(
                [str(exe_path), "-config", str(cfg_path)],
                cwd=str(exe_path.parent),
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
                creationflags=flags
            )
            for _ in range(10):
                time.sleep(0.4)
                if is_port_open(8317):
                    return True
        except Exception:
            pass
    return is_port_open(8317)


def call_llm(
    prompt: str,
    system_prompt: str = "You are an expert academic research assistant.",
    model: Optional[str] = None,
    temperature: float = 0.2,
    max_tokens: int = 4096
) -> str:
    """Calls local CLI Proxy API (8317) using OpenAI-compatible chat completions."""
    ensure_cliproxy_running()
    models_to_try = [model or CLIPROXY_DEFAULT_MODEL, "gemini-3-flash", "gemini-3.8-flash-high", "kimi-k3-256k"]
    seen = set()
    ordered_models = [m for m in models_to_try if not (m in seen or seen.add(m))]

    last_err = ""
    for m in ordered_models:
        try:
            url = f"{CLIPROXY_BASE_URL.rstrip('/')}/chat/completions"
            payload = {
                "model": m,
                "messages": [
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": prompt}
                ],
                "temperature": temperature,
                "max_tokens": max_tokens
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
            with opener.open(req, timeout=60) as resp:
                data = json.loads(resp.read().decode("utf-8"))
                choices = data.get("choices", [])
                if choices:
                    content = choices[0].get("message", {}).get("content", "")
                    if content:
                        return content.strip()
        except Exception as e:
            last_err = str(e)
            continue

    raise RuntimeError(f"CLI Proxy API 调用失败 (8317): {last_err}")


# ==============================================================================
# 2. Project Literature Workspace & Reading Tracker Management
# ==============================================================================

def get_literature_paths(project_dir: str) -> Dict[str, Path]:
    root = Path(project_dir).resolve()
    # If user right-clicked inside literature/pdfs, climb up to project root
    if root.name in ("pdfs", "translated", "ocr_notes") and root.parent.name == "literature":
        root = root.parent.parent
    elif root.name == "literature":
        root = root.parent

    lit_dir = root / "literature"
    return {
        "project_root": root,
        "lit_dir": lit_dir,
        "pdfs_dir": lit_dir / "pdfs",
        "translated_dir": lit_dir / "translated",
        "ocr_dir": lit_dir / "ocr_notes",
        "bib_file": lit_dir / "references.bib",
        "tracker_json": lit_dir / "reading_tracker.json",
        "tracker_md": lit_dir / "reading_tracker.md",
    }


def ensure_project_literature(project_dir: str) -> Dict[str, Path]:
    paths = get_literature_paths(project_dir)
    paths["pdfs_dir"].mkdir(parents=True, exist_ok=True)
    paths["translated_dir"].mkdir(parents=True, exist_ok=True)
    paths["ocr_dir"].mkdir(parents=True, exist_ok=True)

    if not paths["bib_file"].exists():
        paths["bib_file"].write_text(
            f"% Unified Project References (Managed by Junzan Scholar Studio)\n"
            f"% Project: {paths['project_root'].name}\n\n",
            encoding="utf-8"
        )

    if not paths["tracker_json"].exists():
        paths["tracker_json"].write_text("[]", encoding="utf-8")
        render_reading_tracker_md(project_dir)

    return paths


def load_tracker_items(project_dir: str) -> List[Dict[str, Any]]:
    paths = ensure_project_literature(project_dir)
    try:
        return json.loads(paths["tracker_json"].read_text(encoding="utf-8"))
    except Exception:
        return []


def save_tracker_items(project_dir: str, items: List[Dict[str, Any]]) -> Path:
    paths = ensure_project_literature(project_dir)
    paths["tracker_json"].write_text(json.dumps(items, ensure_ascii=False, indent=2), encoding="utf-8")
    return render_reading_tracker_md(project_dir, items)


def render_reading_tracker_md(project_dir: str, items: Optional[List[Dict[str, Any]]] = None) -> Path:
    paths = get_literature_paths(project_dir)
    if items is None:
        try:
            items = json.loads(paths["tracker_json"].read_text(encoding="utf-8"))
        except Exception:
            items = []

    total = len(items)
    done_cnt = sum(1 for x in items if x.get("status") == "done" or int(x.get("progress", 0)) >= 100)
    reading_cnt = sum(1 for x in items if x.get("status") == "reading" or (0 < int(x.get("progress", 0)) < 100))
    todo_cnt = total - done_cnt - reading_cnt

    lines = [
        f"# 📚 项目文献库与阅读进度看板 ({paths['project_root'].name})",
        "",
        f"> **统计概览**：共收录 **{total}** 篇文献 | ✅ 已精读：**{done_cnt}** 篇 | 📖 在读：**{reading_cnt}** 篇 | ⏳ 待读：**{todo_cnt}** 篇  ",
        f"> **最后更新**：`{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}` | 题录文件：[references.bib](./references.bib)",
        "",
        "| 状态与进度 | 期刊与中科院分区 | 年份 | 论文标题与作者 | 本地文件与产物 | 核心笔记 / TL;DR |",
        "| :--- | :--- | :---: | :--- | :--- | :--- |"
    ]

    status_map = {
        "todo": "⏳ 待读",
        "reading": "📖 在读",
        "deep": "🔬 精读",
        "done": "✅ 已读"
    }

    for item in items:
        st_code = item.get("status", "todo")
        prog = int(item.get("progress", 0))
        if prog >= 100:
            st_label = "✅ 已读 (100%)"
        elif prog > 0:
            st_label = f"{status_map.get(st_code, '📖 在读')} ({prog}%)"
        else:
            st_label = f"{status_map.get(st_code, '⏳ 待读')} (0%)"

        journal = item.get("journal") or "Academic Venue"
        badge = item.get("rank_badge") or "未定级"
        venue_col = f"**{journal}**<br/>`{badge}`"

        year = item.get("year") or "-"
        title = item.get("title") or item.get("pdf_name", "未命名文献")
        authors = item.get("authors", [])
        first_author = authors[0] if authors else "Unknown"
        if len(authors) > 1:
            first_author += " et al."
        bib_key = item.get("bib_key", "")
        title_col = f"**{title}**<br/>*{first_author}* (`\\cite{{{bib_key}}}`)"

        links = []
        if item.get("pdf_rel"):
            links.append(f"[📄 原文PDF]({item['pdf_rel']})")
        if item.get("translated_rel"):
            links.append(f"[🌐 双语译文]({item['translated_rel']})")
        if item.get("ocr_rel"):
            links.append(f"[🔍 OCR笔记]({item['ocr_rel']})")
        if item.get("doi"):
            links.append(f"[🔗 DOI](https://doi.org/{item['doi']})")
        links_col = "<br/>".join(links) if links else "-"

        notes = (item.get("notes") or "-").replace("\n", " ")
        lines.append(f"| {st_label} | {venue_col} | {year} | {title_col} | {links_col} | {notes} |")

    if not items:
        lines.append("| ⏳ 暂无文献 | - | - | 在侧边栏检索文献或右键任意 PDF 选择「查分区并入库」 | - | - |")

    lines.append("")
    paths["tracker_md"].write_text("\n".join(lines), encoding="utf-8")
    return paths["tracker_md"]


# ==============================================================================
# 3. Literature Search (Web of Science + OpenAlex + Crossref + arXiv) + Ranks
# ==============================================================================

def reconstruct_openalex_abstract(inv_idx: Optional[Dict[str, List[int]]]) -> str:
    if not inv_idx or not isinstance(inv_idx, dict):
        return ""
    word_positions = []
    for word, positions in inv_idx.items():
        for pos in positions:
            word_positions.append((pos, word))
    word_positions.sort(key=lambda x: x[0])
    return " ".join(w for _, w in word_positions)


def make_bib_key(authors: List[str], year: Any, title: str) -> str:
    first_author = "Author"
    if authors:
        raw = authors[0]
        last = raw.split(",")[0].strip() if "," in raw else raw.split()[-1].strip()
        first_author = re.sub(r"[^a-zA-Z]", "", last) or "Author"
    y_str = str(year) if year and str(year).isdigit() else "2025"
    stop = {"the", "a", "an", "on", "for", "in", "of", "and", "with", "to", "from", "by", "at", "study", "based"}
    words = [w for w in re.findall(r"[a-zA-Z]+", title or "") if w.lower() not in stop and len(w) >= 3]
    kw = words[0].capitalize() if words else "Paper"
    return f"{first_author.capitalize()}{y_str}{kw}"


def format_bibtex(item: Dict[str, Any]) -> str:
    bib_key = item.get("bib_key") or make_bib_key(item.get("authors", []), item.get("year"), item.get("title", ""))
    authors_str = " and ".join(item.get("authors", [])) or "Unknown"
    lines = [
        f"@article{{{bib_key},",
        f"  title = {{{item.get('title', '')}}},",
        f"  author = {{{authors_str}}},",
        f"  journal = {{{item.get('journal', '')}}},",
        f"  year = {{{item.get('year', '')}}},",
    ]
    if item.get("volume"):
        lines.append(f"  volume = {{{item['volume']}}},")
    if item.get("pages"):
        lines.append(f"  pages = {{{item['pages']}}},")
    if item.get("doi"):
        lines.append(f"  doi = {{{item['doi']}}},")
    if item.get("rank_badge"):
        lines.append(f"  note = {{{item['rank_badge']}}},")
    lines.append("}")
    return "\n".join(lines)


def search_literature(
    query: str,
    limit: int = 15,
    year_from: Optional[int] = None,
    only_top_or_q1: bool = False,
    sources: str = "openalex,arxiv,wos"
) -> List[Dict[str, Any]]:
    """
    Searches academic databases (Web of Science if WOS_API_KEY present, OpenAlex, arXiv),
    attaches CAS/JCR/IF/CCF journal rankings, BibTeX keys, and Open Access PDF links.
    """
    results: List[Dict[str, Any]] = []
    seen_titles = set()
    src_list = [s.strip().lower() for s in sources.split(",")]

    # 1. Web of Science Starter API (if WOS_API_KEY configured)
    wos_key = os.environ.get("WOS_API_KEY", "").strip()
    if "wos" in src_list and wos_key:
        try:
            wos_q = f"TS=({query})"
            if year_from:
                wos_q += f" AND PY=({year_from}-2027)"
            url = f"https://api.clarivate.com/apis/wos-starter/v1/documents?q={urllib.parse.quote(wos_q)}&limit={min(limit, 25)}"
            req = urllib.request.Request(url, headers={"X-ApiKey": wos_key, "Accept": "application/json"})
            with urllib.request.urlopen(req, timeout=10) as resp:
                data = json.loads(resp.read().decode("utf-8"))
                for doc in data.get("hits", []):
                    title = doc.get("title", "")
                    norm_t = re.sub(r"\W+", "", title.lower())
                    if not title or norm_t in seen_titles:
                        continue
                    seen_titles.add(norm_t)
                    names = doc.get("names", {}).get("authors", [])
                    authors = [a.get("displayName", "") for a in names if a.get("displayName")]
                    source_info = doc.get("source", {})
                    journal = source_info.get("sourceTitle", "")
                    year = source_info.get("publishYear")
                    identifiers = doc.get("identifiers", {})
                    doi = identifiers.get("doi", "")
                    issn = identifiers.get("issn", "")
                    rank = lookup_journal_rank(journal, issn, online_fallback=False)
                    item = {
                        "title": title,
                        "authors": authors,
                        "year": year,
                        "journal": journal,
                        "issn": issn,
                        "doi": doi,
                        "citations": 0,
                        "abstract": "",
                        "pdf_url": f"https://doi.org/{doi}" if doi else "",
                        "source": "Web of Science",
                        "rank_info": rank,
                        "rank_badge": rank["badge"],
                    }
                    item["bib_key"] = make_bib_key(authors, year, title)
                    item["bibtex"] = format_bibtex(item)
                    results.append(item)
        except Exception:
            pass

    # 2. OpenAlex API (250M+ Works, matches SCI/SSCI journals & OA PDFs)
    if "openalex" in src_list:
        try:
            filters = []
            if year_from:
                filters.append(f"publication_year:>={year_from}")
            filter_param = f"&filter={','.join(filters)}" if filters else ""
            fetch_count = min(max(limit * 2, 20), 50)
            url = f"https://api.openalex.org/works?search={urllib.parse.quote(query)}{filter_param}&per-page={fetch_count}"
            req = urllib.request.Request(url, headers={"User-Agent": "JunzanScholarStudio/2.0 (mailto:junzan@scholar.local)"})
            with urllib.request.urlopen(req, timeout=12) as resp:
                data = json.loads(resp.read().decode("utf-8"))
                for w in data.get("results", []):
                    title = (w.get("title") or "").strip()
                    norm_t = re.sub(r"\W+", "", title.lower())
                    if not title or norm_t in seen_titles:
                        continue
                    seen_titles.add(norm_t)

                    authors = []
                    for auth in w.get("authorships", []):
                        name = (auth.get("author") or {}).get("display_name")
                        if name:
                            authors.append(name)

                    loc = w.get("primary_location") or {}
                    src = loc.get("source") or {}
                    journal = src.get("display_name") or ""
                    issn = src.get("issn_l") or ""
                    year = w.get("publication_year")
                    doi = (w.get("doi") or "").replace("https://doi.org/", "").strip()
                    citations = int(w.get("cited_by_count") or 0)
                    abstract = reconstruct_openalex_abstract(w.get("abstract_inverted_index"))

                    oa = w.get("open_access") or {}
                    pdf_url = loc.get("pdf_url") or oa.get("oa_url") or ""

                    rank = lookup_journal_rank(journal, issn, online_fallback=False)
                    if only_top_or_q1 and not (rank.get("top") or rank.get("jcr") == "Q1" or "1区" in rank.get("cas", "")):
                        continue

                    biblio = w.get("biblio") or {}
                    pages = ""
                    if biblio.get("first_page"):
                        pages = f"{biblio['first_page']}-{biblio.get('last_page', '')}".rstrip("-")

                    item = {
                        "title": title,
                        "authors": authors,
                        "year": year,
                        "journal": journal or "Academic Paper",
                        "issn": issn,
                        "doi": doi,
                        "volume": biblio.get("volume") or "",
                        "pages": pages,
                        "citations": citations,
                        "abstract": abstract[:1000],
                        "pdf_url": pdf_url,
                        "source": "OpenAlex/SCI",
                        "rank_info": rank,
                        "rank_badge": rank["badge"],
                    }
                    item["bib_key"] = make_bib_key(authors, year, title)
                    item["bibtex"] = format_bibtex(item)
                    results.append(item)
                    if len(results) >= limit:
                        break
        except Exception:
            pass

    # 3. arXiv API (for latest AI / CS / Mechanics preprints with guaranteed direct PDF links)
    if "arxiv" in src_list and len(results) < limit and not only_top_or_q1:
        try:
            rem = max(5, limit - len(results))
            url = f"http://export.arxiv.org/api/query?search_query=all:{urllib.parse.quote(query)}&start=0&max_results={rem}"
            req = urllib.request.Request(url, headers={"User-Agent": "JunzanScholarStudio/2.0"})
            with urllib.request.urlopen(req, timeout=10) as resp:
                import xml.etree.ElementTree as ET
                root = ET.fromstring(resp.read())
                ns = {"atom": "http://www.w3.org/2005/Atom"}
                for entry in root.findall("atom:entry", ns):
                    title = re.sub(r"\s+", " ", (entry.findtext("atom:title", "", ns) or "")).strip()
                    norm_t = re.sub(r"\W+", "", title.lower())
                    if not title or norm_t in seen_titles:
                        continue
                    seen_titles.add(norm_t)

                    authors = [a.findtext("atom:name", "", ns).strip() for a in entry.findall("atom:author", ns)]
                    pub = entry.findtext("atom:published", "", ns)
                    year = int(pub[:4]) if pub and len(pub) >= 4 else 2025
                    if year_from and year < year_from:
                        continue
                    summary = re.sub(r"\s+", " ", (entry.findtext("atom:summary", "", ns) or "")).strip()
                    entry_id = entry.findtext("atom:id", "", ns)
                    arxiv_id = entry_id.split("/abs/")[-1] if "/abs/" in entry_id else ""
                    pdf_url = f"https://arxiv.org/pdf/{arxiv_id}.pdf" if arxiv_id else ""

                    rank = lookup_journal_rank("arXiv Preprint")
                    item = {
                        "title": title,
                        "authors": authors,
                        "year": year,
                        "journal": f"arXiv:{arxiv_id}" if arxiv_id else "arXiv",
                        "issn": "",
                        "doi": f"10.48550/arXiv.{arxiv_id.split('v')[0]}" if arxiv_id else "",
                        "citations": 0,
                        "abstract": summary[:1000],
                        "pdf_url": pdf_url,
                        "source": "arXiv",
                        "rank_info": rank,
                        "rank_badge": rank["badge"],
                    }
                    item["bib_key"] = make_bib_key(authors, year, title)
                    item["bibtex"] = format_bibtex(item)
                    results.append(item)
        except Exception:
            pass

    return results[:limit]


# ==============================================================================
# 4. Local PDF DOI Extraction, Metadata Lookup, Ingestion & Progress Tracking
# ==============================================================================

def lookup_metadata_by_doi(doi: str) -> Optional[Dict[str, Any]]:
    clean_doi = doi.strip().replace("https://doi.org/", "").replace("http://doi.org/", "")
    if not clean_doi:
        return None

    # Try OpenAlex by DOI first
    try:
        url = f"https://api.openalex.org/works/https://doi.org/{urllib.parse.quote(clean_doi)}"
        req = urllib.request.Request(url, headers={"User-Agent": "JunzanScholarStudio/2.0"})
        with urllib.request.urlopen(req, timeout=8) as resp:
            w = json.loads(resp.read().decode("utf-8"))
            title = w.get("title") or ""
            authors = [(a.get("author") or {}).get("display_name", "") for a in w.get("authorships", [])]
            loc = w.get("primary_location") or {}
            src = loc.get("source") or {}
            journal = src.get("display_name") or ""
            issn = src.get("issn_l") or ""
            year = w.get("publication_year")
            rank = lookup_journal_rank(journal, issn, online_fallback=True)
            biblio = w.get("biblio") or {}
            item = {
                "title": title,
                "authors": [a for a in authors if a],
                "year": year,
                "journal": journal,
                "issn": issn,
                "doi": clean_doi,
                "volume": biblio.get("volume") or "",
                "pages": biblio.get("first_page") or "",
                "citations": int(w.get("cited_by_count") or 0),
                "abstract": reconstruct_openalex_abstract(w.get("abstract_inverted_index"))[:800],
                "rank_info": rank,
                "rank_badge": rank["badge"]
            }
            item["bib_key"] = make_bib_key(item["authors"], year, title)
            item["bibtex"] = format_bibtex(item)
            return item
    except Exception:
        pass

    # Fallback to Crossref API
    try:
        url = f"https://api.crossref.org/works/{urllib.parse.quote(clean_doi)}"
        req = urllib.request.Request(url, headers={"User-Agent": "JunzanScholarStudio/2.0"})
        with urllib.request.urlopen(req, timeout=8) as resp:
            msg = json.loads(resp.read().decode("utf-8")).get("message", {})
            titles = msg.get("title", [])
            title = titles[0] if titles else ""
            authors = []
            for a in msg.get("author", []):
                given = a.get("given", "")
                family = a.get("family", "")
                authors.append(f"{given} {family}".strip())
            containers = msg.get("container-title", [])
            journal = containers[0] if containers else ""
            issns = msg.get("ISSN", [])
            issn = issns[0] if issns else ""
            issued = msg.get("published-print") or msg.get("published-online") or msg.get("created") or {}
            date_parts = issued.get("date-parts", [[None]])
            year = date_parts[0][0] if date_parts and date_parts[0] else None
            rank = lookup_journal_rank(journal, issn, online_fallback=True)
            item = {
                "title": title,
                "authors": authors,
                "year": year,
                "journal": journal,
                "issn": issn,
                "doi": clean_doi,
                "citations": int(msg.get("is-referenced-by-count") or 0),
                "abstract": "",
                "rank_info": rank,
                "rank_badge": rank["badge"]
            }
            item["bib_key"] = make_bib_key(authors, year, title)
            item["bibtex"] = format_bibtex(item)
            return item
    except Exception:
        return None


def extract_pdf_metadata(pdf_path: Path) -> Dict[str, Any]:
    """Extracts DOI or Title from the first 2 pages of a PDF and resolves full metadata & journal partition."""
    text_head = ""
    meta_title = ""
    try:
        import fitz  # PyMuPDF
        doc = fitz.open(str(pdf_path))
        meta = doc.metadata or {}
        meta_title = meta.get("title", "") or ""
        meta_doi = meta.get("subject", "") or meta.get("keywords", "") or ""
        for i in range(min(2, len(doc))):
            text_head += doc[i].get_text("text") + "\n"
        doc.close()
        text_head = meta_doi + "\n" + text_head
    except Exception:
        pass

    # Look for DOI pattern
    doi_match = re.search(r"\b(10\.\d{4,9}/[-._;()/:A-Za-z0-9]+)\b", text_head)
    if doi_match:
        raw_doi = doi_match.group(1).rstrip(".,;)")
        resolved = lookup_metadata_by_doi(raw_doi)
        if resolved and resolved.get("title"):
            return resolved

    # Fallback: search by filename or first-page title
    stem_clean = re.sub(r"[_-]+", " ", pdf_path.stem).strip()
    query_title = meta_title if (len(meta_title) > 12 and "untitled" not in meta_title.lower()) else stem_clean
    if len(query_title) > 8:
        candidates = search_literature(query_title, limit=1)
        if candidates:
            return candidates[0]

    rank = lookup_journal_rank("")
    fallback = {
        "title": stem_clean,
        "authors": ["Unknown"],
        "year": datetime.now().year,
        "journal": "Local PDF",
        "issn": "",
        "doi": "",
        "citations": 0,
        "abstract": text_head[:400].strip(),
        "rank_info": rank,
        "rank_badge": rank["badge"],
    }
    fallback["bib_key"] = make_bib_key(["Author"], fallback["year"], stem_clean)
    fallback["bibtex"] = format_bibtex(fallback)
    return fallback


def append_to_bib_file(bib_file: Path, bib_key: str, bibtex_str: str) -> None:
    existing = bib_file.read_text(encoding="utf-8") if bib_file.exists() else ""
    if f"{{{bib_key}," not in existing:
        with open(bib_file, "a", encoding="utf-8") as f:
            f.write("\n" + bibtex_str.strip() + "\n")


def ingest_local_pdf(
    pdf_path_str: str,
    project_dir: Optional[str] = None,
    rename_standard: bool = True
) -> Dict[str, Any]:
    """
    Ingests a PDF into the project's `literature/pdfs/` folder:
    - Extracts DOI, title, authors, journal, and CAS/JCR partition
    - Copies/renames PDF into `literature/pdfs/`
    - Appends BibTeX to `literature/references.bib`
    - Registers entry in `literature/reading_tracker.md`
    """
    src_pdf = Path(pdf_path_str).resolve()
    if not src_pdf.exists():
        raise FileNotFoundError(f"找不到 PDF 文件: {src_pdf}")

    proj_root = project_dir or str(src_pdf.parent)
    paths = ensure_project_literature(proj_root)
    meta = extract_pdf_metadata(src_pdf)

    year = meta.get("year") or datetime.now().year
    abbr = (meta.get("rank_info") or {}).get("abbr") or "Paper"
    authors = meta.get("authors") or ["Author"]
    first_last = authors[0].split(",")[0].split()[-1] if authors[0] else "Author"
    first_last = re.sub(r"[^a-zA-Z0-9\u4e00-\u9fa5]", "", first_last) or "Author"
    short_title = re.sub(r"[^a-zA-Z0-9\u4e00-\u9fa5]+", "_", (meta.get("title") or src_pdf.stem))[:45].strip("_")

    if rename_standard:
        dest_name = f"{year}_{abbr}_{first_last}_{short_title}.pdf"
    else:
        dest_name = src_pdf.name

    dest_pdf = paths["pdfs_dir"] / dest_name
    if src_pdf.resolve() != dest_pdf.resolve():
        shutil.copy2(str(src_pdf), str(dest_pdf))

    append_to_bib_file(paths["bib_file"], meta["bib_key"], meta["bibtex"])

    items = load_tracker_items(str(paths["project_root"]))
    existing_idx = next(
        (i for i, x in enumerate(items) if x.get("bib_key") == meta["bib_key"] or x.get("pdf_name") == dest_name),
        None
    )

    record = {
        "bib_key": meta["bib_key"],
        "title": meta.get("title", dest_name),
        "authors": meta.get("authors", []),
        "year": year,
        "journal": meta.get("journal", ""),
        "doi": meta.get("doi", ""),
        "rank_badge": meta.get("rank_badge", "未定级"),
        "rank_info": meta.get("rank_info", {}),
        "pdf_name": dest_name,
        "pdf_path": str(dest_pdf),
        "pdf_rel": f"./pdfs/{dest_name}",
        "translated_rel": "",
        "ocr_rel": "",
        "status": "todo",
        "progress": 0,
        "notes": meta.get("abstract", "")[:160] + ("..." if len(meta.get("abstract", "")) > 160 else ""),
        "updated_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    }

    if existing_idx is not None:
        # Preserve reading progress & translated/ocr links
        old = items[existing_idx]
        record["status"] = old.get("status", "todo")
        record["progress"] = old.get("progress", 0)
        record["translated_rel"] = old.get("translated_rel", "")
        record["ocr_rel"] = old.get("ocr_rel", "")
        if old.get("notes"):
            record["notes"] = old["notes"]
        items[existing_idx] = record
    else:
        items.insert(0, record)

    tracker_md = save_tracker_items(str(paths["project_root"]), items)
    return {
        "status": "success",
        "paper": record,
        "bib_file": str(paths["bib_file"]),
        "tracker_md": str(tracker_md)
    }


def ingest_searched_paper(paper_data: Dict[str, Any], project_dir: str) -> Dict[str, Any]:
    """Downloads PDF (if available) and registers a searched paper into the project's literature library."""
    paths = ensure_project_literature(project_dir)
    title = paper_data.get("title", "Untitled")
    authors = paper_data.get("authors", ["Author"])
    year = paper_data.get("year") or datetime.now().year
    journal = paper_data.get("journal", "")
    doi = paper_data.get("doi", "")
    rank = paper_data.get("rank_info") or lookup_journal_rank(journal, paper_data.get("issn", ""), online_fallback=True)
    bib_key = paper_data.get("bib_key") or make_bib_key(authors, year, title)
    paper_data["bib_key"] = bib_key
    paper_data["rank_badge"] = rank.get("badge", "")
    bibtex = paper_data.get("bibtex") or format_bibtex(paper_data)

    append_to_bib_file(paths["bib_file"], bib_key, bibtex)

    abbr = rank.get("abbr") or "Paper"
    first_last = re.sub(r"[^a-zA-Z0-9\u4e00-\u9fa5]", "", authors[0].split(",")[0].split()[-1]) if authors else "Author"
    short_title = re.sub(r"[^a-zA-Z0-9\u4e00-\u9fa5]+", "_", title)[:45].strip("_")
    pdf_name = f"{year}_{abbr}_{first_last}_{short_title}.pdf"
    dest_pdf = paths["pdfs_dir"] / pdf_name

    pdf_downloaded = False
    pdf_url = paper_data.get("pdf_url", "")
    if pdf_url and (pdf_url.endswith(".pdf") or "arxiv.org/pdf" in pdf_url):
        try:
            req = urllib.request.Request(pdf_url, headers={"User-Agent": "Mozilla/5.0"})
            with urllib.request.urlopen(req, timeout=20) as resp:
                content = resp.read()
                if content[:4] == b"%PDF":
                    dest_pdf.write_bytes(content)
                    pdf_downloaded = True
        except Exception:
            pass

    items = load_tracker_items(project_dir)
    existing_idx = next((i for i, x in enumerate(items) if x.get("bib_key") == bib_key), None)

    record = {
        "bib_key": bib_key,
        "title": title,
        "authors": authors,
        "year": year,
        "journal": journal,
        "doi": doi,
        "rank_badge": rank.get("badge", ""),
        "rank_info": rank,
        "pdf_name": pdf_name if pdf_downloaded else "",
        "pdf_path": str(dest_pdf) if pdf_downloaded else "",
        "pdf_rel": f"./pdfs/{pdf_name}" if pdf_downloaded else "",
        "translated_rel": "",
        "ocr_rel": "",
        "status": "todo",
        "progress": 0,
        "notes": (paper_data.get("abstract") or "")[:160],
        "updated_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    }

    if existing_idx is not None:
        items[existing_idx].update({k: v for k, v in record.items() if v})
    else:
        items.insert(0, record)

    tracker_md = save_tracker_items(project_dir, items)
    return {
        "status": "success",
        "pdf_downloaded": pdf_downloaded,
        "paper": record,
        "bib_file": str(paths["bib_file"]),
        "tracker_md": str(tracker_md)
    }


def update_reading_progress(
    project_dir: str,
    identifier: str,
    status: str = "reading",
    progress: int = 50,
    notes: Optional[str] = None
) -> Dict[str, Any]:
    """Updates reading progress (0-100%), status (todo/reading/deep/done), and notes by bib_key or PDF filename."""
    paths = ensure_project_literature(project_dir)
    items = load_tracker_items(project_dir)
    target_name = Path(identifier).name if ("/" in identifier or "\\" in identifier) else identifier

    matched = None
    for item in items:
        if (
            item.get("bib_key") == identifier
            or item.get("pdf_name") == target_name
            or Path(item.get("pdf_name", "")).stem == Path(target_name).stem
        ):
            item["status"] = status
            item["progress"] = max(0, min(100, int(progress)))
            if notes is not None and notes.strip():
                item["notes"] = notes.strip()
            item["updated_at"] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            matched = item
            break

    # If the PDF was not yet ingested, ingest it first then update progress
    if matched is None and os.path.exists(identifier) and identifier.lower().endswith(".pdf"):
        ing = ingest_local_pdf(identifier, project_dir, rename_standard=False)
        return update_reading_progress(project_dir, ing["paper"]["bib_key"], status, progress, notes)

    if matched is None:
        raise ValueError(f"未在当前项目文献看板中找到: {identifier}")

    tracker_md = save_tracker_items(project_dir, items)
    return {"status": "success", "paper": matched, "tracker_md": str(tracker_md)}


# ==============================================================================
# 5. Right-Click PDF Bilingual Translation (PDF2zh + CLI Proxy API 8317)
# ==============================================================================

def translate_pdf_document(
    pdf_path_str: str,
    project_dir: Optional[str] = None,
    mode: str = "auto",
    max_pages: int = 30
) -> Dict[str, Any]:
    """
    Translates an academic PDF into Chinese/Bilingual format:
    1. Automatically connects to CLI Proxy API (127.0.0.1:8317/v1, key: sk-unified-proxy).
    2. If mode in ('pdf2zh', 'auto') and D:/zotero_translate/Scripts/pdf2zh.exe exists, invokes pdf2zh
       to generate layout-preserving `<stem>-dual.pdf` and `<stem>-mono.pdf`.
    3. Also generates an instant `<stem>_双语精读.md` side-by-side bilingual Markdown with AI structured summary,
       formulas preserved, and page-by-page parallel translation so the user can immediately read & annotate in VS Code!
    """
    pdf_path = Path(pdf_path_str).resolve()
    if not pdf_path.exists():
        raise FileNotFoundError(f"PDF 文件不存在: {pdf_path}")

    proj_root = project_dir or str(pdf_path.parent)
    paths = ensure_project_literature(proj_root)
    out_dir = paths["translated_dir"]

    # First ensure the PDF is registered in reading tracker
    try:
        ing = ingest_local_pdf(str(pdf_path), str(paths["project_root"]), rename_standard=False)
        bib_key = ing["paper"]["bib_key"]
    except Exception:
        bib_key = pdf_path.stem

    dual_pdf_path = out_dir / f"{pdf_path.stem}-dual.pdf"
    mono_pdf_path = out_dir / f"{pdf_path.stem}-mono.pdf"
    bilingual_md_path = out_dir / f"{pdf_path.stem}_双语伴读.md"

    pdf2zh_exe = Path(r"D:\zotero_translate\Scripts\pdf2zh.exe")
    pdf2zh_ok = False

    if mode in ("pdf2zh", "both") and pdf2zh_exe.exists():
        ensure_cliproxy_running()
        env = os.environ.copy()
        env["PYTHONUTF8"] = "1"
        env["OPENAI_BASE_URL"] = CLIPROXY_BASE_URL
        env["OPENAI_API_KEY"] = CLIPROXY_API_KEY
        env["OPENAI_MODEL"] = CLIPROXY_DEFAULT_MODEL
        cmd = [
            str(pdf2zh_exe),
            str(pdf_path),
            "-s", "openai",
            "-lo", "zh",
            "-o", str(out_dir)
        ]
        try:
            flags = subprocess.CREATE_NO_WINDOW if os.name == "nt" else 0
            subprocess.run(cmd, env=env, cwd=str(out_dir), timeout=300, creationflags=flags)
            if dual_pdf_path.exists():
                pdf2zh_ok = True
        except Exception:
            pass

    # Always generate the high-speed Side-by-Side Bilingual Markdown via CLI Proxy API (8317)
    import fitz
    doc = fitz.open(str(pdf_path))
    num_pages = min(len(doc), max_pages)
    pages_text: List[Tuple[int, str]] = []
    for idx in range(num_pages):
        txt = doc[idx].get_text("text").strip()
        if txt:
            pages_text.append((idx + 1, txt))
    doc.close()

    # Generate Executive Summary & Core Contributions first
    first_pages_sample = "\n\n".join(t[:2000] for _, t in pages_text[:3])
    summary_prompt = (
        "请用中文为这篇学术论文生成结构化精读导读（保留专业英文术语缩写与 LaTeX 公式）：\n"
        "1. **一句话核心贡献 (TL;DR)**\n"
        "2. **研究背景与痛点 (Motivation)**\n"
        "3. **核心方法与创新点 (Methodology)**\n"
        "4. **关键实验结论与指标 (Key Results)**\n\n"
        f"论文前几页内容：\n{first_pages_sample[:4500]}"
    )
    try:
        exec_summary = call_llm(
            summary_prompt,
            system_prompt="你是资深科研审稿人与学术翻译专家，输出严谨、清晰的 Markdown。"
        )
    except Exception as e:
        exec_summary = f"*(AI 导读生成失败: {e})*"

    def translate_page_chunk(args_tuple: Tuple[int, str]) -> Tuple[int, str, str]:
        pno, raw_txt = args_tuple
        clean_txt = re.sub(r"-\n([a-z])", r"\1", raw_txt)
        clean_txt = re.sub(r"\n{3,}", "\n\n", clean_txt).strip()
        if len(clean_txt) < 40:
            return pno, clean_txt, ""
        t_prompt = (
            "请将以下论文第 " + str(pno) + " 页的英文内容精准翻译为地道的学术中文。"
            "要求：保留所有数学公式（使用 $...$ 或 $$...$$）、图表编号（如 Fig. 1, Table 2）和文献引用标记；"
            "只输出中文译文，不要寒暄：\n\n" + clean_txt[:3500]
        )
        try:
            zh_txt = call_llm(
                t_prompt,
                system_prompt="你是顶刊学术论文专业译者，译文准确、流畅、符合中文学术规范。"
            )
        except Exception as err:
            zh_txt = f"[本页翻译异常: {err}]"
        return pno, clean_txt, zh_txt

    with ThreadPoolExecutor(max_workers=4) as pool:
        translated_pages = list(pool.map(translate_page_chunk, pages_text))

    md_lines = [
        f"# 🌐 论文双语对照伴读：{pdf_path.stem}",
        "",
        f"> **原文件**：[📄 {pdf_path.name}]({pdf_path.as_uri()}) | **翻译引擎**：`CLI Proxy API (8317) - {CLIPROXY_DEFAULT_MODEL}`  ",
    ]
    if dual_pdf_path.exists():
        md_lines.append(f"> **排版保留双语 PDF**：[📑 {dual_pdf_path.name}](./{dual_pdf_path.name})")
    md_lines.extend([
        "",
        "## 📌 AI 核心精读导读 (Executive Summary)",
        "",
        exec_summary,
        "",
        "---",
        "",
        "## 📖 逐页中英双语对照 (Side-by-Side Bilingual Reading)",
        ""
    ])

    for pno, en_txt, zh_txt in translated_pages:
        md_lines.extend([
            f"### 📄 第 {pno} 页 (Page {pno})",
            "",
            "#### 🇨🇳 中文学术精译",
            "",
            zh_txt or "*(本页无有效正文)*",
            "",
            "<details><summary>🇬🇧 展开查看第 " + str(pno) + " 页英文原文 (Original English)</summary>",
            "",
            "```text",
            en_txt,
            "```",
            "</details>",
            "",
            "---",
            ""
        ])

    bilingual_md_path.write_text("\n".join(md_lines), encoding="utf-8")

    # Update tracker item with translated file link & progress
    items = load_tracker_items(str(paths["project_root"]))
    rel_link = f"./translated/{dual_pdf_path.name}" if pdf2zh_ok else f"./translated/{bilingual_md_path.name}"
    for item in items:
        if item.get("bib_key") == bib_key or Path(item.get("pdf_name", "")).stem == pdf_path.stem:
            item["translated_rel"] = rel_link
            if int(item.get("progress", 0)) < 30:
                item["progress"] = 30
                item["status"] = "reading"
            break
    save_tracker_items(str(paths["project_root"]), items)

    return {
        "status": "success",
        "bilingual_md": str(bilingual_md_path),
        "dual_pdf": str(dual_pdf_path) if dual_pdf_path.exists() else "",
        "mono_pdf": str(mono_pdf_path) if mono_pdf_path.exists() else "",
        "open_file": str(dual_pdf_path) if (pdf2zh_ok and mode == "pdf2zh") else str(bilingual_md_path)
    }


# ==============================================================================
# 6. Right-Click PDF Deep OCR, Formula & Table Extraction
# ==============================================================================

def ocr_and_extract_pdf(
    pdf_path_str: str,
    project_dir: Optional[str] = None,
    engine: str = "auto"
) -> Dict[str, Any]:
    """
    Runs deep OCR, LaTeX formula recovery, figure cropping, and experimental table extraction
    via `skills/ccc-paper-converter/ccc_converter_tool.py` + LLM formula/table enhancement.
    """
    pdf_path = Path(pdf_path_str).resolve()
    if not pdf_path.exists():
        raise FileNotFoundError(f"PDF 文件不存在: {pdf_path}")

    proj_root = project_dir or str(pdf_path.parent)
    paths = ensure_project_literature(proj_root)
    target_dir = paths["ocr_dir"] / pdf_path.stem
    target_dir.mkdir(parents=True, exist_ok=True)

    converter_script = SKILLS_MCP_ROOT / "skills" / "ccc-paper-converter" / "ccc_converter_tool.py"
    cmd = [
        PYTHON_EXE,
        str(converter_script),
        "convert",
        "-i", str(pdf_path),
        "-o", str(target_dir),
        "--engine", engine
    ]
    flags = subprocess.CREATE_NO_WINDOW if os.name == "nt" else 0
    proc = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace", creationflags=flags)

    # Locate generated markdown file
    md_candidates = list(target_dir.rglob("*.md"))
    main_md = target_dir / f"{pdf_path.stem}.md"
    if not main_md.exists() and md_candidates:
        main_md = md_candidates[0]

    # Also extract high-res embedded images from PDF if not already extracted
    img_dir = target_dir / "figures"
    img_dir.mkdir(parents=True, exist_ok=True)
    extracted_images = []
    try:
        import fitz
        doc = fitz.open(str(pdf_path))
        for page_index in range(len(doc)):
            page = doc[page_index]
            image_list = page.get_images(full=True)
            for img_idx, img_info in enumerate(image_list[:6]):
                xref = img_info[0]
                base_image = doc.extract_image(xref)
                image_bytes = base_image["image"]
                if len(image_bytes) < 8192:  # Skip tiny icons
                    continue
                ext = base_image["ext"]
                img_name = f"page{page_index+1}_fig{img_idx+1}.{ext}"
                img_path = img_dir / img_name
                img_path.write_bytes(image_bytes)
                extracted_images.append(img_name)
        doc.close()
    except Exception:
        pass

    if main_md.exists() and extracted_images:
        content = main_md.read_text(encoding="utf-8", errors="replace")
        if "## 🖼️ 提取的高清论文配图" not in content:
            fig_section = ["\n\n---\n\n## 🖼️ 提取的高清论文配图 (Extracted Figures)\n"]
            for img_name in extracted_images[:20]:
                fig_section.append(f"### {img_name}\n![{img_name}](./figures/{img_name})\n")
            main_md.write_text(content + "\n".join(fig_section), encoding="utf-8")

    # Update tracker item with OCR link
    items = load_tracker_items(str(paths["project_root"]))
    for item in items:
        if Path(item.get("pdf_name", "")).stem == pdf_path.stem:
            item["ocr_rel"] = f"./ocr_notes/{pdf_path.stem}/{main_md.name}"
            if int(item.get("progress", 0)) < 60:
                item["progress"] = 60
                item["status"] = "deep"
            break
    save_tracker_items(str(paths["project_root"]), items)

    return {
        "status": "success" if main_md.exists() else "error",
        "ocr_md": str(main_md) if main_md.exists() else "",
        "figures_count": len(extracted_images),
        "output_dir": str(target_dir),
        "log": (proc.stdout or "")[-500:]
    }


# ==============================================================================
# 7. Office Full Compatibility (TeX/MD <-> Word .docx, Templates, Audit)
# ==============================================================================

JOURNAL_TEMPLATES = {
    "elsevier": ("elsevier_standard.docx", "elsevier-with-titles.csl", "Elsevier 标准期刊 (TUST / AutCon / CompGeotech)"),
    "asce": ("asce_journal.docx", "asce.csl", "ASCE 美国土木工程师学会期刊"),
    "cg": ("computers_and_geotechnics.docx", "computers-and-geotechnics.csl", "Computers and Geotechnics 专属模板"),
    "landslides": ("landslides.docx", "landslides.csl", "Landslides (Springer) 专属模板"),
    "ieee": ("ieee_transactions.docx", "ieee.csl", "IEEE Transactions 双栏/标准模板"),
    "springer": ("springer_nature.docx", "springer-basic-author-date.csl", "Springer Nature 期刊模板"),
    "chinese": ("chinese_core_journal.docx", "chinese-gb7714-numeric.csl", "中文核心 / EI 期刊 (GB/T 7714)"),
}


def convert_to_journal_word(
    source_file_str: str,
    template_key: str = "elsevier",
    bib_file_str: Optional[str] = None,
    output_docx_str: Optional[str] = None
) -> Dict[str, Any]:
    """
    Converts `.tex` or `.md` into a publication-grade `.docx` manuscript using
    `skills/tex-to-word-converter` templates, CSL citation styles, OMML formulas, and three-line tables.
    """
    src = Path(source_file_str).resolve()
    if not src.exists():
        raise FileNotFoundError(f"源文件不存在: {src}")

    converter_root = SKILLS_MCP_ROOT / "skills" / "tex-to-word-converter"
    tpl_file, csl_file, tpl_desc = JOURNAL_TEMPLATES.get(template_key.lower(), JOURNAL_TEMPLATES["elsevier"])
    ref_doc = converter_root / "templates" / tpl_file
    csl_path = converter_root / "csl_styles" / csl_file

    # Auto-detect .bib file in project literature/ or current folder
    bib_path = Path(bib_file_str) if bib_file_str else None
    if not bib_path or not bib_path.exists():
        candidates = list(src.parent.glob("*.bib")) + list((src.parent / "literature").glob("*.bib"))
        if candidates:
            bib_path = candidates[0]

    out_docx = Path(output_docx_str) if output_docx_str else src.with_name(f"{src.stem}_{template_key}.docx")

    if src.suffix.lower() == ".tex":
        script = converter_root / "scripts" / "convert_tex_to_docx.py"
        cmd = [
            PYTHON_EXE,
            str(script),
            "--tex", str(src),
            "--output", str(out_docx),
            "--template", str(ref_doc),
            "--csl", str(csl_path)
        ]
        if bib_path and bib_path.exists():
            cmd.extend(["--bib", str(bib_path)])
    else:
        # Markdown to Journal Word via Pandoc + Post-processor
        cmd = [
            "pandoc",
            str(src),
            "-o", str(out_docx),
            "--from", "markdown+tex_math_dollars+raw_tex+pipe_tables",
            "--to", "docx"
        ]
        if ref_doc.exists():
            cmd.extend(["--reference-doc", str(ref_doc)])
        if bib_path and bib_path.exists():
            cmd.extend(["--citeproc", "--bibliography", str(bib_path)])
            if csl_path.exists():
                cmd.extend(["--csl", str(csl_path)])

    flags = subprocess.CREATE_NO_WINDOW if os.name == "nt" else 0
    proc = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace", creationflags=flags)

    return {
        "status": "success" if out_docx.exists() else "error",
        "output_docx": str(out_docx),
        "template_used": tpl_desc,
        "bib_used": str(bib_path) if (bib_path and bib_path.exists()) else "None",
        "log": (proc.stdout or "") + "\n" + (proc.stderr or "")
    }


def audit_or_extract_word(docx_path_str: str, action: str = "audit") -> Dict[str, Any]:
    """
    Either audits a `.docx` file for journal compliance (`audit`) or converts `.docx` back to Markdown (`to-md`).
    """
    docx_path = Path(docx_path_str).resolve()
    if not docx_path.exists():
        raise FileNotFoundError(f"Word 文件不存在: {docx_path}")

    if action == "audit":
        audit_script = SKILLS_MCP_ROOT / "skills" / "tex-to-word-converter" / "scripts" / "audit_docx_compliance.py"
        cmd = [PYTHON_EXE, str(audit_script), str(docx_path)]
        flags = subprocess.CREATE_NO_WINDOW if os.name == "nt" else 0
        proc = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace", creationflags=flags)
        report_md = docx_path.with_name(f"{docx_path.stem}_合规审查报告.md")
        report_content = f"# 📋 期刊 Word 格式合规审查报告：{docx_path.name}\n\n```text\n{proc.stdout}\n{proc.stderr}\n```\n"
        report_md.write_text(report_content, encoding="utf-8")
        return {
            "status": "success",
            "report_md": str(report_md),
            "summary": proc.stdout.strip()
        }
    else:
        out_md = docx_path.with_suffix(".md")
        media_dir = docx_path.parent / f"{docx_path.stem}_media"
        cmd = [
            "pandoc",
            str(docx_path),
            "-o", str(out_md),
            "--to", "markdown-simple_tables+pipe_tables+tex_math_dollars",
            f"--extract-media={media_dir}",
            "--track-changes=all"
        ]
        flags = subprocess.CREATE_NO_WINDOW if os.name == "nt" else 0
        proc = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace", creationflags=flags)
        return {
            "status": "success" if out_md.exists() else "error",
            "output_md": str(out_md),
            "log": proc.stderr
        }


# ==============================================================================
# 8. CLI Entrypoint for VS Code Extension & Terminal Usage
# ==============================================================================

def main():
    parser = argparse.ArgumentParser(description="Junzan Scholar Studio Unified CLI & Engine")
    sub = parser.add_subparsers(dest="cmd", required=True)

    # 1. init
    p_init = sub.add_parser("init", help="Initialize literature/ directory in a project")
    p_init.add_argument("--project", required=True)

    # 2. search
    p_search = sub.add_parser("search", help="Search academic literature with CAS/JCR rank")
    p_search.add_argument("--query", required=True)
    p_search.add_argument("--limit", type=int, default=15)
    p_search.add_argument("--year-from", type=int, default=None)
    p_search.add_argument("--only-top", action="store_true")

    # 3. rank
    p_rank = sub.add_parser("rank", help="Lookup journal CAS/JCR/IF/CCF rank")
    p_rank.add_argument("--journal", default="")
    p_rank.add_argument("--issn", default="")

    # 4. ingest-pdf
    p_ingest = sub.add_parser("ingest-pdf", help="Extract DOI & rank from local PDF and add to project")
    p_ingest.add_argument("--pdf", required=True)
    p_ingest.add_argument("--project", default=None)
    p_ingest.add_argument("--no-rename", action="store_true")

    # 5. ingest-json
    p_ing_json = sub.add_parser("ingest-json", help="Ingest searched paper JSON into project")
    p_ing_json.add_argument("--data", required=True)
    p_ing_json.add_argument("--project", required=True)

    # 6. progress
    p_prog = sub.add_parser("progress", help="Update reading progress and notes")
    p_prog.add_argument("--project", required=True)
    p_prog.add_argument("--id", required=True)
    p_prog.add_argument("--status", default="reading")
    p_prog.add_argument("--progress", type=int, default=50)
    p_prog.add_argument("--notes", default=None)

    # 7. list-tracker
    p_list = sub.add_parser("list-tracker", help="List all papers in project reading tracker")
    p_list.add_argument("--project", required=True)

    # 8. translate-pdf
    p_trans = sub.add_parser("translate-pdf", help="Translate PDF to bilingual Markdown/PDF via 8317")
    p_trans.add_argument("--pdf", required=True)
    p_trans.add_argument("--project", default=None)
    p_trans.add_argument("--mode", default="auto", choices=["auto", "pdf2zh", "fast"])

    # 9. ocr-pdf
    p_ocr = sub.add_parser("ocr-pdf", help="Deep OCR & formula/table extraction from PDF")
    p_ocr.add_argument("--pdf", required=True)
    p_ocr.add_argument("--project", default=None)
    p_ocr.add_argument("--engine", default="auto")

    # 10. to-word
    p_word = sub.add_parser("to-word", help="Convert TeX or Markdown to Journal Word (.docx)")
    p_word.add_argument("--source", required=True)
    p_word.add_argument("--template", default="elsevier")
    p_word.add_argument("--bib", default=None)
    p_word.add_argument("--output", default=None)

    # 11. word-tool
    p_wtool = sub.add_parser("word-tool", help="Audit .docx compliance or convert .docx to Markdown")
    p_wtool.add_argument("--docx", required=True)
    p_wtool.add_argument("--action", default="audit", choices=["audit", "to-md"])

    # 12. ai-text
    p_ai = sub.add_parser("ai-text", help="Translate or polish selected academic text via 8317")
    p_ai.add_argument("--text", required=True)
    p_ai.add_argument("--task", default="translate", choices=["translate", "polish", "deai", "cite"])

    args = parser.parse_args()
    try:
        if args.cmd == "init":
            paths = ensure_project_literature(args.project)
            res = {"status": "success", "tracker_md": str(paths["tracker_md"]), "lit_dir": str(paths["lit_dir"])}
        elif args.cmd == "search":
            papers = search_literature(args.query, limit=args.limit, year_from=args.year_from, only_top_or_q1=args.only_top)
            res = {"status": "success", "count": len(papers), "results": papers}
        elif args.cmd == "rank":
            res = {"status": "success", "rank": lookup_journal_rank(args.journal, args.issn, online_fallback=True)}
        elif args.cmd == "ingest-pdf":
            res = ingest_local_pdf(args.pdf, args.project, rename_standard=not args.no_rename)
        elif args.cmd == "ingest-json":
            res = ingest_searched_paper(json.loads(args.data), args.project)
        elif args.cmd == "progress":
            res = update_reading_progress(args.project, args.id, args.status, args.progress, args.notes)
        elif args.cmd == "list-tracker":
            paths = ensure_project_literature(args.project)
            items = load_tracker_items(args.project)
            res = {"status": "success", "items": items, "tracker_md": str(paths["tracker_md"])}
        elif args.cmd == "translate-pdf":
            res = translate_pdf_document(args.pdf, args.project, mode=args.mode)
        elif args.cmd == "ocr-pdf":
            res = ocr_and_extract_pdf(args.pdf, args.project, engine=args.engine)
        elif args.cmd == "to-word":
            res = convert_to_journal_word(args.source, args.template, args.bib, args.output)
        elif args.cmd == "word-tool":
            res = audit_or_extract_word(args.docx, args.action)
        elif args.cmd == "ai-text":
            prompts = {
                "translate": "请将以下学术段落精准互译（英文译为地道学术中文，中文译为SCI顶刊地道英文，保留所有LaTeX公式与引用）：\n\n",
                "polish": "请按SCI一区顶刊（如 Automation in Construction / TUST）学术规范润色以下段落，提升严谨性与可读性，并给出修改说明：\n\n",
                "deai": "请对以下学术段落进行「去AI味（Anti-AI Tone）」改写，消除生硬连接词与套话，使其像人类资深学者手写：\n\n",
                "cite": "请分析以下学术论点，给出最契合的检索关键词建议，并生成一段带有标准引文占位符的文献综述支撑句：\n\n"
            }
            ans = call_llm(prompts[args.task] + args.text)
            res = {"status": "success", "result": ans}
        else:
            res = {"status": "error", "message": f"Unknown command: {args.cmd}"}
    except Exception as e:
        res = {"status": "error", "message": str(e)}

    print(json.dumps(res, ensure_ascii=False))


if __name__ == "__main__":
    main()

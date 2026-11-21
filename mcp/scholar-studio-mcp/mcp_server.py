#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Junzan Scholar Studio - Unified Model Context Protocol (MCP) Server
===================================================================
Exposes all academic research, literature search, CAS journal partition lookup,
project reading progress tracking, PDF bilingual translation (via 8317),
MinerU/Docling deep OCR, and LaTeX/Markdown <-> Office Word tools to AI Agents.
"""

import os
import sys
import json
from pathlib import Path
from typing import Dict, Any

if sys.platform == "win32":
    try:
        sys.stdin.reconfigure(encoding="utf-8", errors="replace")
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
        sys.stderr.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass

CURRENT_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(CURRENT_DIR))

from journal_ranks import lookup_journal_rank
from scholar_engine import (
    ensure_project_literature,
    search_literature,
    ingest_local_pdf,
    ingest_searched_paper,
    update_reading_progress,
    load_tracker_items,
    translate_pdf_document,
    ocr_and_extract_pdf,
    convert_to_journal_word,
    audit_or_extract_word,
    call_llm
)

TOOLS_SCHEMA = [
    {
        "name": "scholar_search_literature",
        "description": "在 Web of Science / OpenAlex / arXiv 中检索学术论文，自动附带中科院分区 (1区Top-4区)、JCR分区、影响因子、BibTeX 与 PDF 下载链接。",
        "inputSchema": {
            "type": "object",
            "properties": {
                "query": {"type": "string", "description": "检索关键词（支持英文学术关键词）"},
                "limit": {"type": "integer", "default": 10, "description": "返回论文数量上限"},
                "year_from": {"type": "integer", "description": "起始发表年份（如 2022）"},
                "only_top_or_q1": {"type": "boolean", "default": False, "description": "是否仅筛选中科院1区/Top或JCR Q1顶刊"}
            },
            "required": ["query"]
        }
    },
    {
        "name": "scholar_lookup_journal_rank",
        "description": "查询指定期刊或会议的中科院分区 (CAS)、是否 Top、JCR 分区、影响因子 (IF) 与 CCF 等级。",
        "inputSchema": {
            "type": "object",
            "properties": {
                "journal_name": {"type": "string", "description": "期刊或会议全称"},
                "issn": {"type": "string", "description": "可选 ISSN 号"}
            },
            "required": ["journal_name"]
        }
    },
    {
        "name": "scholar_ingest_pdf",
        "description": "将本地 PDF 论文归档入当前项目的 literature/ 文献库：自动识别 DOI、匹配中科院分区、规范化重命名 PDF、写入 references.bib 并登记到 reading_tracker.md 阅读看板。",
        "inputSchema": {
            "type": "object",
            "properties": {
                "pdf_path": {"type": "string", "description": "本地 PDF 文件绝对路径"},
                "project_dir": {"type": "string", "description": "目标科研项目根目录"},
                "rename_standard": {"type": "boolean", "default": True, "description": "是否按 年份_期刊_作者_标题.pdf 规范重命名"}
            },
            "required": ["pdf_path"]
        }
    },
    {
        "name": "scholar_update_reading_progress",
        "description": "更新项目文献的阅读进度百分比 (0-100%)、状态 (todo/reading/deep/done) 和核心阅读笔记，同步刷新 reading_tracker.md 看板。",
        "inputSchema": {
            "type": "object",
            "properties": {
                "project_dir": {"type": "string", "description": "科研项目根目录"},
                "identifier": {"type": "string", "description": "文献的 bib_key 或 PDF 文件名/路径"},
                "status": {"type": "string", "enum": ["todo", "reading", "deep", "done"], "default": "reading"},
                "progress": {"type": "integer", "default": 50, "description": "阅读进度百分比 0-100"},
                "notes": {"type": "string", "description": "核心结论或阅读批注"}
            },
            "required": ["project_dir", "identifier"]
        }
    },
    {
        "name": "scholar_translate_pdf",
        "description": "调用本地 CLI Proxy API (8317) 与 PDF2zh 将英文学术 PDF 翻译为中英双语对照文档（含 AI 核心导读、逐页双语对照 Markdown 及排版保留双语 PDF）。",
        "inputSchema": {
            "type": "object",
            "properties": {
                "pdf_path": {"type": "string", "description": "待翻译的 PDF 文件路径"},
                "project_dir": {"type": "string", "description": "项目根目录（可选）"},
                "mode": {"type": "string", "enum": ["auto", "pdf2zh", "fast"], "default": "auto"}
            },
            "required": ["pdf_path"]
        }
    },
    {
        "name": "scholar_ocr_and_extract_pdf",
        "description": "对论文 PDF 执行深度 OCR 解析（MinerU / Docling / PyMuPDF），提取全文 LaTeX 数学公式、三线实验数据表和高清配图到项目的 literature/ocr_notes/ 目录。",
        "inputSchema": {
            "type": "object",
            "properties": {
                "pdf_path": {"type": "string", "description": "PDF 文件路径"},
                "project_dir": {"type": "string", "description": "项目根目录（可选）"},
                "engine": {"type": "string", "enum": ["auto", "mineru", "docling", "native"], "default": "auto"}
            },
            "required": ["pdf_path"]
        }
    },
    {
        "name": "scholar_convert_to_word",
        "description": "将 LaTeX (.tex) 或 Markdown (.md) 论文转换为出版级期刊 Word (.docx)，自动绑定项目 references.bib、注入期刊 CSL 引文样式、原生公式与标准三线表。",
        "inputSchema": {
            "type": "object",
            "properties": {
                "source_file": {"type": "string", "description": ".tex 或 .md 源文件路径"},
                "template": {
                    "type": "string",
                    "enum": ["elsevier", "asce", "cg", "landslides", "ieee", "springer", "chinese"],
                    "default": "elsevier",
                    "description": "期刊 Word 模板类型"
                },
                "bib_file": {"type": "string", "description": "可选 .bib 文件路径（默认自动扫描项目目录）"}
            },
            "required": ["source_file"]
        }
    },
    {
        "name": "scholar_word_compliance_or_extract",
        "description": "对 Word (.docx) 稿件执行期刊投稿格式合规审查 (audit)，或将导师/合作者批注修改后的 Word (.docx) 反向提取回 Markdown (to-md)。",
        "inputSchema": {
            "type": "object",
            "properties": {
                "docx_path": {"type": "string", "description": ".docx 文件路径"},
                "action": {"type": "string", "enum": ["audit", "to-md"], "default": "audit"}
            },
            "required": ["docx_path"]
        }
    }
]


def handle_tool_call(name: str, args: Dict[str, Any]) -> Any:
    if name == "scholar_search_literature":
        return search_literature(
            query=args["query"],
            limit=int(args.get("limit", 10)),
            year_from=args.get("year_from"),
            only_top_or_q1=bool(args.get("only_top_or_q1", False))
        )
    elif name == "scholar_lookup_journal_rank":
        return lookup_journal_rank(args.get("journal_name", ""), args.get("issn", ""), online_fallback=True)
    elif name == "scholar_ingest_pdf":
        return ingest_local_pdf(
            pdf_path_str=args["pdf_path"],
            project_dir=args.get("project_dir"),
            rename_standard=bool(args.get("rename_standard", True))
        )
    elif name == "scholar_update_reading_progress":
        return update_reading_progress(
            project_dir=args["project_dir"],
            identifier=args["identifier"],
            status=args.get("status", "reading"),
            progress=int(args.get("progress", 50)),
            notes=args.get("notes")
        )
    elif name == "scholar_translate_pdf":
        return translate_pdf_document(
            pdf_path_str=args["pdf_path"],
            project_dir=args.get("project_dir"),
            mode=args.get("mode", "auto")
        )
    elif name == "scholar_ocr_and_extract_pdf":
        return ocr_and_extract_pdf(
            pdf_path_str=args["pdf_path"],
            project_dir=args.get("project_dir"),
            engine=args.get("engine", "auto")
        )
    elif name == "scholar_convert_to_word":
        return convert_to_journal_word(
            source_file_str=args["source_file"],
            template_key=args.get("template", "elsevier"),
            bib_file_str=args.get("bib_file")
        )
    elif name == "scholar_word_compliance_or_extract":
        return audit_or_extract_word(
            docx_path_str=args["docx_path"],
            action=args.get("action", "audit")
        )
    else:
        raise ValueError(f"Unknown tool: {name}")


def send_response(msg: Dict[str, Any]) -> None:
    sys.stdout.write(json.dumps(msg, ensure_ascii=False) + "\n")
    sys.stdout.flush()


def main():
    for raw_line in sys.stdin:
        line = raw_line.strip()
        if not line:
            continue
        try:
            req = json.loads(line)
        except Exception:
            continue

        method = req.get("method", "")
        msg_id = req.get("id")

        if method == "initialize":
            send_response({
                "jsonrpc": "2.0",
                "id": msg_id,
                "result": {
                    "protocolVersion": "2024-11-05",
                    "capabilities": {"tools": {}},
                    "serverInfo": {"name": "junzan-scholar-studio-mcp", "version": "1.0.0"}
                }
            })
        elif method == "notifications/initialized":
            continue
        elif method == "tools/list":
            send_response({
                "jsonrpc": "2.0",
                "id": msg_id,
                "result": {"tools": TOOLS_SCHEMA}
            })
        elif method == "tools/call":
            params = req.get("params", {})
            t_name = params.get("name", "")
            t_args = params.get("arguments", {}) or {}
            try:
                res = handle_tool_call(t_name, t_args)
                send_response({
                    "jsonrpc": "2.0",
                    "id": msg_id,
                    "result": {
                        "content": [{"type": "text", "text": json.dumps(res, ensure_ascii=False, indent=2)}],
                        "isError": False
                    }
                })
            except Exception as err:
                send_response({
                    "jsonrpc": "2.0",
                    "id": msg_id,
                    "result": {
                        "content": [{"type": "text", "text": f"Error executing {t_name}: {err}"}],
                        "isError": True
                    }
                })
        elif msg_id is not None:
            send_response({
                "jsonrpc": "2.0",
                "id": msg_id,
                "result": {}
            })


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Build a 100+ node Knowledge Graph for <WORKSPACE_ROOT>\\Junzan_Wiki.

1. Scans all real project directories under <WORKSPACE_ROOT>\\, MCP servers under skills_mcp\\mcp\\,
   and key skill clusters under skills_mcp\\skills\\.
2. Extracts real evidence (README, chat/_索引.md, dir structure, file extensions) without fabricating metrics.
3. Generates interlinked Obsidian Markdown pages (Domains, Projects, Datasets, Tech/Methods, MCPs)
   while preserving hand-crafted core pages.
4. Regenerates INDEX.md, appends to LOG.md, and builds a self-contained zero-CDN interactive
   force-directed Knowledge Graph HTML workbench (00_Dashboard/knowledge_graph.html).
"""

from __future__ import annotations

import datetime
import json
import math
import re
import sys
from pathlib import Path

if sys.platform == "win32":
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
        sys.stderr.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass

PROJECT_ROOT = Path(r"<WORKSPACE_ROOT>")
VAULT_ROOT = PROJECT_ROOT / "Junzan_Wiki"
TODAY = datetime.date.today().isoformat()

SKIP_ROOT_DIRS = {
    "Junzan_Wiki",
    "_curve_digitization_push_stage",
}

# Hand-crafted pages to preserve (we still parse them into the graph)
HANDCRAFTED_PROJECT_MAP = {
    "constitutive_relation": "01_Projects/混凝土本构-PIHRAC.md",
    "深南项目": "01_Projects/深南项目.md",
    "skills_mcp": "01_Projects/skills_mcp中枢.md",
}

DOMAINS = [
    ("DOM-混凝土与固废材料", "混凝土与固废材料", "再生混凝土本构、固废基胶凝材料、冻融/碳化耐久性、灌浆与涂饰材料"),
    ("DOM-岩土与隧道工程", "岩土与隧道工程", "深南高铁矿山法隧道智能爆破、围岩分级、边坡稳定与基坑拓扑"),
    ("DOM-金属与结构工程", "金属与结构工程", "铝合金稳定性与本构预测、网壳拓扑优化、焊缝视觉检测与3D打印建筑"),
    ("DOM-AI科研中枢与软件平台", "AI科研中枢与软件平台", "skills_mcp技能中枢、ML-STUDIO、ResearchOS、数字孪生与多设备协同"),
    ("DOM-跨学科与工具应用", "跨学科与工具应用", "量化交易、文献库资产、浏览器自动化与通用效率工具"),
]

# Tech/Method entities: (slug, display_name, domain_label, keywords, desc)
TECH_SPECS = [
    ("TECH-PyTorch深度学习", "PyTorch 深度学习", "AI科研中枢与软件平台", ["pytorch", "torch", "cuda", "neural", "cnn", "resnet", "transformer"], "深度学习训练与推理核心框架，广泛用于视觉识别、时序预测与物理引导网络。"),
    ("TECH-集成树模型", "CatBoost / XGBoost / LightGBM", "AI科研中枢与软件平台", ["catboost", "xgboost", "lightgbm", "gbdt", "random forest", "梯度提升", "随机森林", "机器学习"], "表格型土木与材料力学性能建模主力基线模型家族。"),
    ("TECH-PINN与PIML物理引导", "PINN / PIML 物理引导建模", "混凝土与固废材料", ["pinn", "piml", "physics-informed", "physics informed", "物理引导", "本构", "constitutive"], "将力学边界、单调性约束或控制方程嵌入神经网络，兼顾预测精度与物理一致性。"),
    ("TECH-SHAP与PDP可解释性", "SHAP / PDP 机理可解释分析", "混凝土与固废材料", ["shap", "pdp", "partial dependence", "可解释", "交互网络"], "定量解析材料配合比与地质特征对力学响应的边际效应与高阶交互机理。"),
    ("TECH-多目标优化与逆向设计", "多目标优化与逆向设计", "混凝土与固废材料", ["multi_objective", "pareto", "nsga", "优化", "逆向设计", "拓扑优化", "topology"], "结合代理模型与进化算法，在强度、成本、碳排与鲁棒性间求解帕累托前沿。"),
    ("TECH-YOLO与视觉检测", "YOLO / 视觉缺陷检测", "金属与结构工程", ["yolo", "weld", "焊缝", "缺陷检测", "object detection", "掌子面识别"], "面向工业焊缝与隧道掌子面的实时目标检测与轻量化视觉模型。"),
    ("TECH-SAM与图像分割", "SAM 半自动标注与图像分割", "岩土与隧道工程", ["sam", "segment", "分割", "标注", "ct", "孔隙", "骨料分布"], "结合 Segment Anything 等视觉基础模型实现掌子面节理与混凝土微结构半自动分割。"),
    ("TECH-Abaqus与数值模拟", "Abaqus 有限元与数值模拟", "岩土与隧道工程", ["abaqus", "fem", "有限元", "数值模拟", "cae", "孔隙场"], "用于结构受力、隧道爆破与细观骨料力学行为的有限元仿真与参数化批处理。"),
    ("TECH-Origin科研绘图规范", "Origin 原生科研绘图规范", "AI科研中枢与软件平台", ["origin", "figure", "绘图", "plot", "svg", "chart", "vivid", "ppt"], "全项目统一 Times New Roman、白底高对比、向内主刻度与 600 DPI / 矢量 PDF 出版级出图规范。"),
    ("TECH-向量库与RAG知识检索", "向量库与 RAG / LLM-Wiki", "AI科研中枢与软件平台", ["vector", "rag", "chroma", "faiss", "knowledge_base", "wiki", "知识库", "llm"], "面向工程报告与科研文献的语义检索、结构化知识库与编译式 LLM-Wiki 体系。"),
    ("TECH-LaTeX与学术出版流水线", "LaTeX / Word 学术出版流水线", "AI科研中枢与软件平台", ["latex", ".tex", "docx", "paper", "开题报告", "论文", "manuscript", "bibtex", "zotero"], "Markdown/LaTeX 迭代定稿、GB/T 7714 引文核验、Word 规范排版与审稿自检闭环。"),
    ("TECH-Web全栈与桌面工作台", "FastAPI / Web / 桌面工作台", "AI科研中枢与软件平台", ["fastapi", "react", "vue", "electron", "web", "app", "studio", "server.py", "html", "platform", "数字孪生"], "将科研算法封装为可交互的 Web 平台、可视化看板与桌面软件（如 ML Studio、隧智云）。"),
    ("TECH-自动化与MCP协议", "MCP 协议与多 Agent 自动化", "AI科研中枢与软件平台", ["mcp", "agent", "playwright", "browser", "skill", "codex", "antigravity", "cursor"], "基于 Model Context Protocol 与浏览器/桌面驱动实现跨工具自动化编排。"),
]


def safe_slug(name: str) -> str:
    return re.sub(r'[\\/:*?"<>|]+', "-", name).strip()


def classify_domain(name: str, text: str) -> tuple[str, str]:
    s = (name + " " + text[:1500]).lower()
    if any(k in s for k in ["混凝土", "本构", "constitutive", "pihrac", "固废", "灌浆", "涂饰", "碳化", "冻融", "骨料", "孔隙"]):
        return "DOM-混凝土与固废材料", "混凝土与固废材料"
    if any(k in s for k in ["深南", "隧道", "suizhiyun", "隧智云", "岩土", "基坑", "脆性", "边坡", "爆破"]):
        return "DOM-岩土与隧道工程", "岩土与隧道工程"
    if any(k in s for k in ["铝", "网壳", "weld", "焊缝", "3d打印", "拓扑优化"]):
        return "DOM-金属与结构工程", "金属与结构工程"
    if any(k in s for k in ["skills_mcp", "ml-studio", "reasearchos", "researchos", "数字孪生", "digital-twin", "digital-xiaoli", "多电脑连接器", "reconstruction", "browser-use", "杂项助手", "如何用好ai"]):
        return "DOM-AI科研中枢与软件平台", "AI科研中枢与软件平台"
    return "DOM-跨学科与工具应用", "跨学科与工具应用"


def inspect_project(proj_dir: Path) -> dict:
    entries = list(proj_dir.iterdir())
    dirs = sorted([e.name for e in entries if e.is_dir() and not e.name.startswith(".")])
    files = sorted([e.name for e in entries if e.is_file()])

    sample_text_parts = [proj_dir.name, " ".join(dirs), " ".join(files)]
    summary = ""
    for doc_name in ("README.md", "AGENTS.md"):
        dp = proj_dir / doc_name
        if dp.is_file():
            txt = dp.read_text(encoding="utf-8", errors="ignore")
            sample_text_parts.append(txt[:2500])
            if doc_name == "README.md" and not summary:
                for line in txt.splitlines():
                    clean = line.strip().lstrip("#").strip()
                    if clean and not clean.startswith("![") and not clean.startswith("<") and not clean.startswith("[") and len(clean) >= 6:
                        summary = clean[:140]
                        break

    chat_idx = proj_dir / "chat" / "_索引.md"
    chat_count = 0
    if chat_idx.is_file():
        ctxt = chat_idx.read_text(encoding="utf-8", errors="ignore")
        m = re.search(r"归档会话总数\*\*：(\d+)", ctxt)
        if m:
            chat_count = int(m.group(1))
        sample_text_parts.append(ctxt[:1200])

    # Quick shallow scan (depth <= 2) for keywords & data folders
    sub_names = []
    for d in dirs[:15]:
        sub = proj_dir / d
        try:
            for child in list(sub.iterdir())[:20]:
                sub_names.append(child.name)
        except Exception:
            pass
    sample_text_parts.append(" ".join(sub_names))
    blob = "\n".join(sample_text_parts).lower()

    dom_slug, dom_label = classify_domain(proj_dir.name, blob)

    matched_techs = []
    for t_slug, t_name, _, kws, _ in TECH_SPECS:
        if any(k in blob for k in kws):
            matched_techs.append(t_slug)

    # Check if project has explicit data/paper/code assets
    has_data = any(d.lower() in {"data", "dataset", "datasets", "数据", "数据集"} or "data" in d.lower() for d in dirs)
    has_paper = any("paper" in d.lower() or "论文" in d or "开题" in d for d in dirs) or any(f.endswith((".tex", ".docx")) for f in files)
    has_ppt = any("ppt" in d.lower() for d in dirs) or any(f.endswith(".pptx") for f in files)

    return {
        "name": proj_dir.name,
        "path": str(proj_dir),
        "dirs": dirs,
        "files": files,
        "summary": summary or f"本地科研/工程项目目录 `{proj_dir.name}`（含 {len(dirs)} 个子目录、{len(files)} 个顶层文件）。",
        "chat_index": str(chat_idx) if chat_idx.is_file() else "",
        "chat_count": chat_count,
        "domain_slug": dom_slug,
        "domain_label": dom_label,
        "techs": matched_techs,
        "has_data": has_data,
        "has_paper": has_paper,
        "has_ppt": has_ppt,
    }


def write_domains(projects_by_dom: dict[str, list[str]]):
    dom_dir = VAULT_ROOT / "00_Domains"
    dom_dir.mkdir(parents=True, exist_ok=True)
    for slug, label, desc in DOMAINS:
        links = projects_by_dom.get(slug, [])
        lines = [
            "---",
            "type: domain",
            f"title: {label}",
            f"domain: {label}",
            "status: active",
            f"updated: {TODAY}",
            "tags:",
            "  - domain",
            f"  - {label}",
            "---",
            "",
            f"# 🌐 领域枢纽：{label}",
            "",
            f"> 归属索引：[[INDEX]] | 工作台：[[00_Dashboard/Workbench]]",
            "",
            f"{desc}",
            "",
            f"## 归属项目（共 {len(links)} 个）",
            "",
        ]
        for l in sorted(links):
            lines.append(f"- [[{l}]]")
        (dom_dir / f"{slug}.md").write_text("\n".join(lines) + "\n", encoding="utf-8")


def write_tech_nodes(tech_to_projects: dict[str, list[str]]):
    m_dir = VAULT_ROOT / "03_Methods"
    m_dir.mkdir(parents=True, exist_ok=True)
    for slug, name, dom_label, _, desc in TECH_SPECS:
        projs = sorted(set(tech_to_projects.get(slug, [])))
        if not projs:
            continue
        lines = [
            "---",
            "type: method",
            f"title: {name}",
            f"domain: {dom_label}",
            "status: active",
            f"updated: {TODAY}",
            "tags:",
            "  - method",
            "  - tech-stack",
            "---",
            "",
            f"# ⚙️ {name}",
            "",
            f"> 归属索引：[[INDEX]] | 中枢底座：[[01_Projects/skills_mcp中枢]]",
            "",
            f"## 核心定位",
            desc,
            "",
            f"## 已应用项目（共 {len(projs)} 个）",
            "",
        ]
        for p in projs:
            lines.append(f"- [[{p}]]")
        (m_dir / f"{slug}.md").write_text("\n".join(lines) + "\n", encoding="utf-8")


def write_mcp_nodes() -> list[tuple[str, str]]:
    mcp_root = PROJECT_ROOT / "skills_mcp" / "mcp"
    out_dir = VAULT_ROOT / "06_MCP_and_Tools"
    out_dir.mkdir(parents=True, exist_ok=True)
    created: list[tuple[str, str]] = []
    if not mcp_root.exists():
        return created
    for d in sorted(mcp_root.iterdir()):
        if not d.is_dir() or d.name.startswith("."):
            continue
        slug = f"MCP-{safe_slug(d.name)}"
        rel_no_ext = f"06_MCP_and_Tools/{slug}"
        related_techs = ["03_Methods/TECH-自动化与MCP协议"]
        low = d.name.lower()
        if any(k in low for k in ["scholar", "arxiv", "paper", "semantic", "academic", "research"]):
            related_techs.append("03_Methods/TECH-LaTeX与学术出版流水线")
        if "abaqus" in low:
            related_techs.append("03_Methods/TECH-Abaqus与数值模拟")
        if "office" in low:
            related_techs.append("03_Methods/MinerU4-Docling-PDF转MD")
        lines = [
            "---",
            "type: tool",
            f"title: MCP · {d.name}",
            "domain: AI科研中枢与软件平台",
            "status: active",
            f"updated: {TODAY}",
            "source_paths:",
            f"  - {d}",
            "tags:",
            "  - mcp",
            "  - tool",
            "---",
            "",
            f"# 🔌 MCP 服务：{d.name}",
            "",
            "> 归属索引：[[INDEX]] | 所属中枢：[[01_Projects/skills_mcp中枢]]",
            "",
            f"- 本地服务目录：`{d}`",
            "- 关联技术栈：" + "、".join(f"[[{t}]]" for t in related_techs),
        ]
        (out_dir / f"{slug}.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
        created.append((rel_no_ext, d.name))
    return created


def write_project_pages(projects: list[dict]) -> tuple[dict[str, list[str]], dict[str, list[str]], list[tuple[str, dict]]]:
    p_dir = VAULT_ROOT / "01_Projects"
    p_dir.mkdir(parents=True, exist_ok=True)
    projects_by_dom: dict[str, list[str]] = {}
    tech_to_projects: dict[str, list[str]] = {}
    all_proj_refs: list[tuple[str, dict]] = []

    for info in projects:
        name = info["name"]
        if name in HANDCRAFTED_PROJECT_MAP:
            rel_no_ext = HANDCRAFTED_PROJECT_MAP[name][:-3]
            # Append domain & tech links block if not present yet
            pfile = VAULT_ROOT / HANDCRAFTED_PROJECT_MAP[name]
            txt = pfile.read_text(encoding="utf-8", errors="ignore")
            dom_link = f"[[00_Domains/{info['domain_slug']}]]"
            if dom_link not in txt:
                extra_links = [dom_link] + [f"[[03_Methods/{t}]]" for t in info["techs"]]
                txt = txt.rstrip() + "\n\n## 图谱自动关联（领域与技术栈）\n- 所属领域：" + dom_link + "\n- 识别技术栈：" + "、".join(f"[[03_Methods/{t}]]" for t in info["techs"]) + "\n"
                pfile.write_text(txt, encoding="utf-8")
        else:
            slug = safe_slug(name)
            rel_no_ext = f"01_Projects/{slug}"
            pfile = p_dir / f"{slug}.md"
            prio = "P1" if (info["chat_count"] >= 5 or info["has_paper"] or info["has_data"]) else "P2"
            lines = [
                "---",
                "type: project",
                f'title: "{name}"',
                f"domain: {info['domain_label']}",
                "status: active",
                f"priority: {prio}",
                f"updated: {TODAY}",
                "source_paths:",
                f"  - {info['path']}",
            ]
            if info["chat_index"]:
                lines.append(f"chat_index: {info['chat_index']}")
            lines += [
                "tags:",
                "  - project",
                f"  - {info['domain_label']}",
                "---",
                "",
                f"# {name}",
                "",
                f"> 归属索引：[[INDEX]] | 领域枢纽：[[00_Domains/{info['domain_slug']}]] | 工作台：[[00_Dashboard/Workbench]]",
                "",
                "## 1. 项目概览",
                f"- {info['summary']}",
                f"- 目录资产：顶层子目录 **{len(info['dirs'])}** 个、文件 **{len(info['files'])}** 个"
                + (f"；已归档跨助手对话 **{info['chat_count']}** 篇" if info["chat_count"] else ""),
                "",
                "## 2. 本地只读路径与关键子目录",
                f"- 根目录：`{info['path']}`",
            ]
            if info["dirs"]:
                lines.append("- 主要子目录：" + "、".join(f"`{d}`" for d in info["dirs"][:12]))
            if info["techs"]:
                lines += [
                    "",
                    "## 3. 关联技术栈与方法",
                    "- " + "、".join(f"[[03_Methods/{t}]]" for t in info["techs"]),
                ]
            if info["has_paper"]:
                lines.append("- 写作与审稿规范：[[03_Methods/论文品味红蓝自检与逐句审计]]、[[05_Decisions_Logs/ADR-环境与科研绘图全局规范]]")
            pfile.write_text("\n".join(lines) + "\n", encoding="utf-8")

        projects_by_dom.setdefault(info["domain_slug"], []).append(rel_no_ext)
        for t in info["techs"]:
            tech_to_projects.setdefault(t, []).append(rel_no_ext)
        all_proj_refs.append((rel_no_ext, info))

    return projects_by_dom, tech_to_projects, all_proj_refs


def update_index(projects_by_dom: dict[str, list[str]], mcp_refs: list[tuple[str, str]], tech_to_projects: dict[str, list[str]]):
    lines = [
        "---",
        "type: index",
        "title: Junzan_Wiki 全局索引",
        f"updated: {TODAY}",
        "---",
        "",
        "# Junzan_Wiki 全局索引 (`INDEX.md`)",
        "",
        "> 🧭 **所有 AI 助手进入工作台的第一站** | 🏠 [[00_Dashboard/Workbench|科研工作台]] | 🕸️ [[00_Dashboard/Knowledge_Map.canvas|关系白板]] | 📜 [[SCHEMA|知识库宪法]] | 🕒 [[05_Decisions_Logs/LOG|演进日志]]",
        "",
        "## 一、 五大领域枢纽（`00_Domains/`）",
        "",
    ]
    for slug, label, desc in DOMAINS:
        cnt = len(projects_by_dom.get(slug, []))
        lines.append(f"- [[00_Domains/{slug}|{label}]]（{cnt} 个项目）— {desc}")

    lines += ["", "## 二、 全量已编译项目（`01_Projects/`）", ""]
    for slug, label, _ in DOMAINS:
        plist = sorted(projects_by_dom.get(slug, []))
        if not plist:
            continue
        lines.append(f"### {label}（{len(plist)}）")
        lines.append("- " + " · ".join(f"[[{p}]]" for p in plist))
        lines.append("")

    lines += [
        "## 三、 数据集卡片（`02_Datasets/`）",
        "- [[02_Datasets/DS-深南隧道多模态数据]]",
        "- [[02_Datasets/DS-再生混凝土本构与CivilConstit-Bench]]",
        "",
        "## 四、 方法与技术栈词条（`03_Methods/`）",
        "- [[03_Methods/MinerU4-Docling-PDF转MD]] · [[03_Methods/论文品味红蓝自检与逐句审计]] · [[03_Methods/论文图表数值提取与自进化建库]]",
    ]
    tech_links = [f"[[03_Methods/{slug}]]" for slug, *_ in TECH_SPECS if tech_to_projects.get(slug)]
    if tech_links:
        lines.append("- " + " · ".join(tech_links))

    lines += ["", f"## 五、 本地 MCP 服务目录（`06_MCP_and_Tools/`，共 {len(mcp_refs)} 个）"]
    if mcp_refs:
        lines.append("- " + " · ".join(f"[[{ref}|{name}]]" for ref, name in mcp_refs))

    lines += [
        "",
        "## 六、 决策与日志（`05_Decisions_Logs/`）",
        "- [[05_Decisions_Logs/ADR-环境与科研绘图全局规范]] · [[05_Decisions_Logs/LOG]]",
    ]

    (VAULT_ROOT / "INDEX.md").write_text("\n".join(lines) + "\n", encoding="utf-8")


def parse_frontmatter_simple(text: str) -> dict[str, str]:
    fm: dict[str, str] = {}
    if not text.startswith("---"):
        return fm
    parts = re.split(r"^---\s*$", text, maxsplit=2, flags=re.MULTILINE)
    if len(parts) < 3:
        return fm
    for line in parts[1].splitlines():
        if ":" in line and not line.startswith(" "):
            k, v = line.split(":", 1)
            fm[k.strip()] = v.strip().strip('"').strip("'")
    # Also grab first source_path
    m = re.search(r"source_paths:\s*\n\s*-\s*(.+)", parts[1])
    if m:
        fm["source_path"] = m.group(1).strip()
    return fm


def build_interactive_html():
    wikilink_re = re.compile(r"!?\[\[([^\[\]]+)\]\]")
    md_files = sorted(p for p in VAULT_ROOT.rglob("*.md") if ".obsidian" not in p.parts and "99_Templates" not in p.parts)

    nodes_map: dict[str, dict] = {}
    basename_to_id: dict[str, str] = {}

    meta_types = {"index", "dashboard", "schema", "log"}
    for p in md_files:
        rel = p.relative_to(VAULT_ROOT).as_posix()[:-3]
        text = p.read_text(encoding="utf-8", errors="ignore")
        fm = parse_frontmatter_simple(text)
        ntype = fm.get("type", "note")
        if ntype in meta_types:
            continue
        title = fm.get("title", p.stem)
        domain = fm.get("domain", "综合")
        src = fm.get("source_path", str(p))
        # Extract concise summary line
        body = re.split(r"^---\s*$", text, maxsplit=2, flags=re.MULTILINE)[-1]
        excerpt = ""
        for line in body.splitlines():
            s = line.strip()
            if s and not s.startswith(("#", ">", "|", "---", "```", "![[")):
                excerpt = re.sub(r"\[\[([^\]|]+)(?:\|([^\]]+))?\]\]", lambda m: m.group(2) or m.group(1).split("/")[-1], s)
                excerpt = excerpt.lstrip("- ").strip()[:180]
                if len(excerpt) >= 8:
                    break
        nodes_map[rel] = {
            "id": rel,
            "label": title if len(title) <= 24 else title[:22] + "…",
            "fullTitle": title,
            "type": ntype,
            "domain": domain,
            "sourcePath": src,
            "vaultFile": str(p),
            "excerpt": excerpt or title,
            "degree": 0,
        }
        basename_to_id[p.stem] = rel

    edges_set: set[tuple[str, str]] = set()
    edges: list[dict] = []

    def infer_edge_label(src_t: str, dst_t: str) -> str:
        if src_t == "index":
            return "索引"
        if src_t == "domain" or dst_t == "domain":
            return "所属领域"
        if dst_t == "dataset" or src_t == "dataset":
            return "使用数据"
        if dst_t == "method" or src_t == "method":
            return "采用方法"
        if dst_t == "tool" or src_t == "tool":
            return "集成工具"
        if dst_t == "decision" or src_t == "decision":
            return "遵循规范"
        return "关联"

    for p in md_files:
        src_id = p.relative_to(VAULT_ROOT).as_posix()[:-3]
        if src_id not in nodes_map:
            continue
        text = p.read_text(encoding="utf-8", errors="ignore")
        body = re.sub(r"```.*?```", "", text, flags=re.DOTALL)
        for m in wikilink_re.finditer(body):
            raw = m.group(1).replace(r"\|", "|").split("|", 1)[0].split("#", 1)[0].strip().replace("\\", "/")
            if raw.endswith(".md"):
                raw = raw[:-3]
            dst_id = raw if raw in nodes_map else basename_to_id.get(raw)
            if not dst_id or dst_id == src_id:
                continue
            # Avoid cluttered edges back to INDEX/Workbench/LOG from every leaf if INDEX already links them
            pair = (src_id, dst_id)
            rev = (dst_id, src_id)
            if pair in edges_set or rev in edges_set:
                continue
            edges_set.add(pair)
            lbl = infer_edge_label(nodes_map[src_id]["type"], nodes_map[dst_id]["type"])
            edges.append({"source": src_id, "target": dst_id, "label": lbl})
            nodes_map[src_id]["degree"] += 1
            nodes_map[dst_id]["degree"] += 1

    graph_data = {
        "generatedAt": TODAY,
        "nodes": list(nodes_map.values()),
        "edges": edges,
    }

    html = f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=device-width, initial-scale=1.0" />
<title>Junzan_Wiki · 科研星云知识图谱工作台</title>
<style>
  :root {{
    --bg: #070b14;
    --panel: rgba(15, 23, 42, 0.88);
    --border: rgba(148, 163, 184, 0.22);
    --text: #e2e8f0;
    --muted: #94a3b8;
    --accent: #38bdf8;
    --edge: rgba(148, 163, 184, 0.22);
  }}
  body.light {{
    --bg: #f8fafc;
    --panel: rgba(255, 255, 255, 0.94);
    --border: rgba(15, 23, 42, 0.14);
    --text: #0f172a;
    --muted: #475569;
    --accent: #0284c7;
    --edge: rgba(100, 116, 139, 0.28);
  }}
  * {{ box-sizing: border-box; margin: 0; padding: 0; }}
  body {{
    font-family: "Segoe UI", "Microsoft YaHei", sans-serif;
    background: var(--bg);
    color: var(--text);
    overflow: hidden;
    height: 100vh;
    width: 100vw;
  }}
  #canvas {{ display: block; width: 100vw; height: 100vh; cursor: grab; }}
  #canvas:active {{ cursor: grabbing; }}
  .topbar {{
    position: fixed; top: 14px; left: 16px; right: 16px;
    display: flex; align-items: center; gap: 10px; flex-wrap: wrap;
    pointer-events: none; z-index: 10;
  }}
  .card {{
    pointer-events: auto;
    background: var(--panel);
    border: 1px solid var(--border);
    backdrop-filter: blur(12px);
    border-radius: 10px;
    padding: 8px 14px;
    display: flex; align-items: center; gap: 10px;
    box-shadow: 0 8px 28px rgba(0,0,0,0.28);
  }}
  .brand {{ font-weight: 700; font-size: 15px; letter-spacing: 0.3px; }}
  .stats {{ font-size: 12px; color: var(--muted); }}
  input[type="text"] {{
    background: transparent; border: 1px solid var(--border); border-radius: 6px;
    color: var(--text); padding: 5px 10px; font-size: 13px; width: 210px; outline: none;
  }}
  input[type="text"]:focus {{ border-color: var(--accent); }}
  button {{
    background: transparent; border: 1px solid var(--border); color: var(--text);
    border-radius: 6px; padding: 5px 10px; font-size: 12px; cursor: pointer;
    transition: all 0.15s;
  }}
  button:hover, button.active {{ background: var(--accent); color: #fff; border-color: var(--accent); }}
  .legend {{
    position: fixed; bottom: 16px; left: 16px; z-index: 10;
    background: var(--panel); border: 1px solid var(--border);
    backdrop-filter: blur(12px); border-radius: 10px; padding: 10px 14px;
    display: flex; gap: 12px; flex-wrap: wrap; font-size: 12px;
  }}
  .leg-item {{ display: flex; align-items: center; gap: 6px; cursor: pointer; opacity: 1; transition: opacity .15s; }}
  .leg-item.off {{ opacity: 0.35; text-decoration: line-through; }}
  .dot {{ width: 10px; height: 10px; border-radius: 50%; display: inline-block; }}
  .drawer {{
    position: fixed; top: 72px; right: 16px; width: 340px; max-height: calc(100vh - 100px);
    overflow-y: auto; z-index: 10;
    background: var(--panel); border: 1px solid var(--border);
    backdrop-filter: blur(14px); border-radius: 12px; padding: 16px;
    display: none; box-shadow: 0 12px 36px rgba(0,0,0,0.35);
  }}
  .drawer.open {{ display: block; }}
  .drawer h3 {{ font-size: 16px; margin-bottom: 6px; line-height: 1.35; }}
  .badge {{
    display: inline-block; font-size: 11px; padding: 2px 8px; border-radius: 999px;
    margin-right: 6px; margin-bottom: 10px; color: #fff;
  }}
  .drawer p {{ font-size: 13px; color: var(--muted); line-height: 1.55; margin-bottom: 10px; }}
  .path-box {{
    font-family: Consolas, monospace; font-size: 11px; padding: 8px;
    border-radius: 6px; background: rgba(148,163,184,0.12); word-break: break-all; margin-bottom: 12px;
  }}
  .nb-list {{ display: flex; flex-wrap: wrap; gap: 6px; margin-top: 6px; }}
  .nb-chip {{
    font-size: 11px; padding: 3px 8px; border-radius: 6px;
    border: 1px solid var(--border); cursor: pointer; background: rgba(56,189,248,0.08);
  }}
  .nb-chip:hover {{ border-color: var(--accent); color: var(--accent); }}
</style>
</head>
<body>
<canvas id="canvas"></canvas>

<div class="topbar">
  <div class="card">
    <span class="brand">🌌 Junzan_Wiki 科研知识图谱</span>
    <span class="stats" id="stats"></span>
  </div>
  <div class="card">
    <input id="search" type="text" placeholder="搜索项目 / 方法 / 数据 / MCP..." />
    <button id="toggleTheme">☀️ 亮/暗切换</button>
    <button id="toggleLabels" class="active">🏷️ 边标签</button>
    <button id="resetView">🎯 重置视角</button>
    <button id="exportPng">📷 导出高清图</button>
  </div>
</div>

<div class="legend" id="legend"></div>

<div class="drawer" id="drawer">
  <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:6px;">
    <span style="font-size:12px;color:var(--muted);">节点详情</span>
    <button id="closeDrawer" style="padding:2px 7px;">✕</button>
  </div>
  <h3 id="dTitle"></h3>
  <div id="dBadges"></div>
  <p id="dExcerpt"></p>
  <div style="font-size:11px;color:var(--muted);margin-bottom:4px;">本机原件路径：</div>
  <div class="path-box" id="dPath"></div>
  <div style="font-size:11px;color:var(--muted);">直接关联节点（点击跳转）：</div>
  <div class="nb-list" id="dNeighbors"></div>
</div>

<script>
const GRAPH = {json.dumps(graph_data, ensure_ascii=False)};

const TYPE_META = {{
  domain:    {{ name: "领域枢纽", color: "#06b6d4" }},
  project:   {{ name: "科研/工程项目", color: "#3b82f6" }},
  dataset:   {{ name: "数据集", color: "#10b981" }},
  method:    {{ name: "方法与技术栈", color: "#f97316" }},
  tool:      {{ name: "MCP服务", color: "#a855f7" }},
  decision:  {{ name: "全局规范ADR", color: "#eab308" }},
  index:     {{ name: "总控索引", color: "#ec4899" }},
  dashboard: {{ name: "工作台", color: "#ec4899" }},
  schema:    {{ name: "宪法规范", color: "#64748b" }},
  log:       {{ name: "演进日志", color: "#64748b" }},
}};

const activeTypes = new Set(Object.keys(TYPE_META));
let showEdgeLabels = true;
let searchQuery = "";
let selectedNode = null;
let hoverNode = null;
let dragNode = null;
let isPanning = false;
let panStart = {{ x: 0, y: 0 }};

const canvas = document.getElementById("canvas");
const ctx = canvas.getContext("2d");
let W = window.innerWidth, H = window.innerHeight;
let dpr = Math.min(window.devicePixelRatio || 1, 2);
let cam = {{ x: 0, y: 0, z: 0.72 }};

function resize() {{
  W = window.innerWidth; H = window.innerHeight;
  canvas.width = W * dpr; canvas.height = H * dpr;
  ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
}}
window.addEventListener("resize", resize);
resize();

// Initialize node positions in domain clusters
const nodes = GRAPH.nodes.map((n, i) => {{
  const angle = (i / GRAPH.nodes.length) * Math.PI * 2;
  const ring = n.type === "index" ? 0 : n.type === "domain" ? 180 : n.type === "method" ? 320 : 480;
  return {{
    ...n,
    x: Math.cos(angle) * ring + (Math.random() - 0.5) * 80,
    y: Math.sin(angle) * ring + (Math.random() - 0.5) * 80,
    vx: 0, vy: 0,
    r: Math.max(6, Math.min(24, 6 + Math.sqrt(n.degree) * 3.1)),
  }};
}});
const nodeById = new Map(nodes.map(n => [n.id, n]));
const edges = GRAPH.edges.map(e => ({{
  source: nodeById.get(e.source),
  target: nodeById.get(e.target),
  label: e.label
}})).filter(e => e.source && e.target);

const adj = new Map(nodes.map(n => [n.id, new Set()]));
edges.forEach(e => {{
  adj.get(e.source.id).add(e.target.id);
  adj.get(e.target.id).add(e.source.id);
}});

document.getElementById("stats").textContent = `${{nodes.length}} 节点 · ${{edges.length}} 关系边 · 更新 ${{GRAPH.generatedAt}}`;

// Legend
const legendEl = document.getElementById("legend");
const shownLegendTypes = ["domain", "project", "dataset", "method", "tool", "decision", "index"];
shownLegendTypes.forEach(t => {{
  const count = nodes.filter(n => n.type === t).length;
  if (!count) return;
  const item = document.createElement("div");
  item.className = "leg-item";
  item.innerHTML = `<span class="dot" style="background:${{TYPE_META[t].color}}"></span><span>${{TYPE_META[t].name}} (${{count}})</span>`;
  item.onclick = () => {{
    if (activeTypes.has(t)) {{ activeTypes.delete(t); item.classList.add("off"); }}
    else {{ activeTypes.add(t); item.classList.remove("off"); }}
  }};
  legendEl.appendChild(item);
}});

// Force simulation
function step() {{
  const kRepel = 13500;
  const kSpring = 0.0065;
  const restLen = 215;
  const kCenter = 0.00085;
  for (let i = 0; i < nodes.length; i++) {{
    const a = nodes[i];
    if (a === dragNode) continue;
    a.vx += -a.x * kCenter * 0.65;
    a.vy += -a.y * kCenter * 1.15;
    for (let j = i + 1; j < nodes.length; j++) {{
      const b = nodes[j];
      let dx = a.x - b.x, dy = a.y - b.y;
      let d2 = dx * dx + dy * dy + 60;
      let f = kRepel / d2;
      let dist = Math.sqrt(d2);
      let fx = (dx / dist) * f, fy = (dy / dist) * f;
      a.vx += fx; a.vy += fy;
      if (b !== dragNode) {{ b.vx -= fx; b.vy -= fy; }}
    }}
  }}
  for (const e of edges) {{
    let dx = e.target.x - e.source.x, dy = e.target.y - e.source.y;
    let dist = Math.sqrt(dx * dx + dy * dy) || 1;
    let f = (dist - restLen) * kSpring;
    let fx = (dx / dist) * f, fy = (dy / dist) * f;
    if (e.source !== dragNode) {{ e.source.vx += fx; e.source.vy += fy; }}
    if (e.target !== dragNode) {{ e.target.vx -= fx; e.target.vy -= fy; }}
  }}
  for (const n of nodes) {{
    if (n === dragNode) continue;
    n.vx *= 0.82; n.vy *= 0.82;
    n.x += n.vx; n.y += n.vy;
  }}
}}

// Pre-warm layout for instant crisp graph
for (let i = 0; i < 260; i++) step();

function screenToWorld(sx, sy) {{
  return {{ x: (sx - W / 2) / cam.z - cam.x, y: (sy - H / 2) / cam.z - cam.y }};
}}

function isMatch(n) {{
  if (!searchQuery) return true;
  const q = searchQuery.toLowerCase();
  return n.fullTitle.toLowerCase().includes(q) || n.domain.toLowerCase().includes(q) || n.excerpt.toLowerCase().includes(q);
}}

function draw() {{
  step();
  const isLight = document.body.classList.contains("light");
  ctx.fillStyle = isLight ? "#f8fafc" : "#070b14";
  ctx.fillRect(0, 0, W, H);

  ctx.save();
  ctx.translate(W / 2, H / 2);
  ctx.scale(cam.z, cam.z);
  ctx.translate(cam.x, cam.y);

  const focus = hoverNode || selectedNode;

  // Draw edges
  for (const e of edges) {{
    if (!activeTypes.has(e.source.type) || !activeTypes.has(e.target.type)) continue;
    const isConnected = focus && (e.source === focus || e.target === focus);
    const dimmed = (focus && !isConnected) || (searchQuery && !isMatch(e.source) && !isMatch(e.target));
    ctx.beginPath();
    ctx.moveTo(e.source.x, e.source.y);
    ctx.lineTo(e.target.x, e.target.y);
    ctx.strokeStyle = isConnected
      ? (isLight ? "rgba(2,132,199,0.75)" : "rgba(56,189,248,0.8)")
      : dimmed
        ? (isLight ? "rgba(148,163,184,0.08)" : "rgba(148,163,184,0.06)")
        : (isLight ? "rgba(100,116,139,0.24)" : "rgba(148,163,184,0.22)");
    ctx.lineWidth = isConnected ? 1.8 / cam.z : 0.9 / cam.z;
    ctx.stroke();

    if (showEdgeLabels && isConnected) {{
      const mx = (e.source.x + e.target.x) / 2;
      const my = (e.source.y + e.target.y) / 2;
      ctx.font = `${{Math.max(9, 11 / cam.z)}}px "Segoe UI", "Microsoft YaHei"`;
      ctx.fillStyle = isLight ? "#0369a1" : "#7dd3fc";
      ctx.textAlign = "center";
      ctx.fillText(e.label, mx, my - 3 / cam.z);
    }}
  }}

  // Draw nodes first, then labels with collision avoidance
  const labelCandidates = [];
  for (const n of nodes) {{
    if (!activeTypes.has(n.type)) continue;
    const color = (TYPE_META[n.type] || {{ color: "#94a3b8" }}).color;
    const isFocus = focus === n;
    const isNb = focus && adj.get(focus.id).has(n.id);
    const matched = isMatch(n);
    const dimmed = (focus && !isFocus && !isNb) || (searchQuery && !matched);

    ctx.save();
    ctx.globalAlpha = dimmed ? 0.14 : 1;

    if (!isLight && (n.degree >= 4 || isFocus)) {{
      ctx.shadowColor = color;
      ctx.shadowBlur = isFocus ? 24 : 14;
    }}
    ctx.beginPath();
    ctx.arc(n.x, n.y, n.r, 0, Math.PI * 2);
    ctx.fillStyle = color;
    ctx.fill();
    if (isFocus || (searchQuery && matched)) {{
      ctx.lineWidth = 2.4 / cam.z;
      ctx.strokeStyle = isLight ? "#0f172a" : "#ffffff";
      ctx.stroke();
    }}
    ctx.restore();

    if (!dimmed) {{
      labelCandidates.push({{ n, isFocus, isNb, matched }});
    }}
  }}

  // Sort labels by priority (focused > domain/dataset > high degree) and skip overlapping boxes
  labelCandidates.sort((a, b) => {{
    const pa = (a.isFocus ? 1000 : 0) + (a.isNb ? 200 : 0) + (a.n.type === "domain" ? 120 : a.n.type === "dataset" ? 90 : 0) + a.n.degree;
    const pb = (b.isFocus ? 1000 : 0) + (b.isNb ? 200 : 0) + (b.n.type === "domain" ? 120 : b.n.type === "dataset" ? 90 : 0) + b.n.degree;
    return pb - pa;
  }});
  const placedBoxes = [];
  for (const item of labelCandidates) {{
    const {{ n, isFocus, isNb, matched }} = item;
    const fontSize = Math.max(10, 12.5 / Math.sqrt(cam.z));
    ctx.font = `${{(isFocus || n.type === "domain" || n.degree >= 8) ? "600 " : ""}}${{fontSize}}px "Segoe UI", "Microsoft YaHei"`;
    const tw = ctx.measureText(n.label).width;
    const th = fontSize * 1.25;
    const lx = n.x - tw / 2 - 4;
    const ly = n.y + n.r + 3;
    const box = {{ x1: lx, y1: ly, x2: lx + tw + 8, y2: ly + th }};
    const collides = !isFocus && !isNb && !(searchQuery && matched) && placedBoxes.some(b =>
      !(box.x2 < b.x1 || box.x1 > b.x2 || box.y2 < b.y1 || box.y1 > b.y2)
    );
    if (collides) continue;
    placedBoxes.push(box);
    ctx.fillStyle = isLight ? "rgba(15,23,42,0.92)" : "rgba(226,232,240,0.94)";
    ctx.textAlign = "center";
    ctx.fillText(n.label, n.x, n.y + n.r + fontSize + 2);
  }}

  ctx.restore();
  requestAnimationFrame(draw);
}}
requestAnimationFrame(draw);

function findNodeAt(sx, sy) {{
  const p = screenToWorld(sx, sy);
  for (let i = nodes.length - 1; i >= 0; i--) {{
    const n = nodes[i];
    if (!activeTypes.has(n.type)) continue;
    const dx = p.x - n.x, dy = p.y - n.y;
    if (dx * dx + dy * dy <= (n.r + 6) * (n.r + 6)) return n;
  }}
  return null;
}}

function openDrawer(n) {{
  selectedNode = n;
  const drawer = document.getElementById("drawer");
  drawer.classList.add("open");
  document.getElementById("dTitle").textContent = n.fullTitle;
  const meta = TYPE_META[n.type] || {{ name: n.type, color: "#64748b" }};
  document.getElementById("dBadges").innerHTML =
    `<span class="badge" style="background:${{meta.color}}">${{meta.name}}</span>` +
    `<span class="badge" style="background:#334155">${{n.domain}}</span>` +
    `<span class="badge" style="background:#1e293b">连接度 ${{n.degree}}</span>`;
  document.getElementById("dExcerpt").textContent = n.excerpt;
  document.getElementById("dPath").textContent = n.sourcePath;
  const nbEl = document.getElementById("dNeighbors");
  nbEl.innerHTML = "";
  Array.from(adj.get(n.id)).slice(0, 30).forEach(nbId => {{
    const nb = nodeById.get(nbId);
    if (!nb) return;
    const chip = document.createElement("span");
    chip.className = "nb-chip";
    chip.textContent = nb.label;
    chip.onclick = () => {{
      cam.x = -nb.x; cam.y = -nb.y; cam.z = Math.max(cam.z, 1.15);
      openDrawer(nb);
    }};
    nbEl.appendChild(chip);
  }});
}}

canvas.addEventListener("mousedown", e => {{
  const hit = findNodeAt(e.clientX, e.clientY);
  if (hit) {{ dragNode = hit; openDrawer(hit); }}
  else {{ isPanning = true; panStart = {{ x: e.clientX, y: e.clientY }}; }}
}});
window.addEventListener("mousemove", e => {{
  if (dragNode) {{
    const p = screenToWorld(e.clientX, e.clientY);
    dragNode.x = p.x; dragNode.y = p.y; dragNode.vx = 0; dragNode.vy = 0;
  }} else if (isPanning) {{
    cam.x += (e.clientX - panStart.x) / cam.z;
    cam.y += (e.clientY - panStart.y) / cam.z;
    panStart = {{ x: e.clientX, y: e.clientY }};
  }} else {{
    hoverNode = findNodeAt(e.clientX, e.clientY);
    canvas.style.cursor = hoverNode ? "pointer" : "grab";
  }}
}});
window.addEventListener("mouseup", () => {{ dragNode = null; isPanning = false; }});
canvas.addEventListener("wheel", e => {{
  e.preventDefault();
  const factor = e.deltaY < 0 ? 1.12 : 0.89;
  cam.z = Math.max(0.2, Math.min(3.5, cam.z * factor));
}}, {{ passive: false }});

document.getElementById("search").addEventListener("input", e => {{ searchQuery = e.target.value.trim(); }});
document.getElementById("toggleTheme").onclick = () => document.body.classList.toggle("light");
document.getElementById("toggleLabels").onclick = e => {{
  showEdgeLabels = !showEdgeLabels;
  e.target.classList.toggle("active", showEdgeLabels);
}};
document.getElementById("resetView").onclick = () => {{ cam = {{ x: 0, y: 0, z: 0.85 }}; selectedNode = null; document.getElementById("drawer").classList.remove("open"); }};
document.getElementById("closeDrawer").onclick = () => {{ selectedNode = null; document.getElementById("drawer").classList.remove("open"); }};
document.getElementById("exportPng").onclick = () => {{
  const a = document.createElement("a");
  a.download = `Junzan_Wiki_Knowledge_Graph_${{GRAPH.generatedAt}}.png`;
  a.href = canvas.toDataURL("image/png");
  a.click();
}};
</script>
</body>
</html>
"""
    out_html = VAULT_ROOT / "00_Dashboard" / "knowledge_graph.html"
    out_html.write_text(html, encoding="utf-8")
    return len(nodes_map), len(edges), out_html


def main() -> int:
    proj_dirs = sorted(
        d for d in PROJECT_ROOT.iterdir()
        if d.is_dir() and not d.name.startswith(".") and d.name not in SKIP_ROOT_DIRS
    )
    projects = [inspect_project(d) for d in proj_dirs]

    projects_by_dom, tech_to_projects, _ = write_project_pages(projects)
    write_domains(projects_by_dom)
    write_tech_nodes(tech_to_projects)
    mcp_refs = write_mcp_nodes()
    update_index(projects_by_dom, mcp_refs, tech_to_projects)

    # Update Obsidian graph.json with domain & MCP colors
    graph_cfg = VAULT_ROOT / ".obsidian" / "graph.json"
    if graph_cfg.is_file():
        g = json.loads(graph_cfg.read_text(encoding="utf-8"))
        g["colorGroups"] = [
            {"query": "path:00_Domains", "color": {"a": 1, "rgb": 440020}},
            {"query": "path:01_Projects", "color": {"a": 1, "rgb": 3900150}},
            {"query": "path:02_Datasets", "color": {"a": 1, "rgb": 1096065}},
            {"query": "path:03_Methods", "color": {"a": 1, "rgb": 16347926}},
            {"query": "path:06_MCP_and_Tools", "color": {"a": 1, "rgb": 11032055}},
            {"query": "path:05_Decisions_Logs", "color": {"a": 1, "rgb": 15381256}},
            {"query": "path:00_Dashboard OR file:INDEX OR file:SCHEMA", "color": {"a": 1, "rgb": 15485081}},
        ]
        g["repelStrength"] = 14.0
        g["linkDistance"] = 180
        graph_cfg.write_text(json.dumps(g, ensure_ascii=False, indent=2), encoding="utf-8")

    # Append to LOG.md
    log_path = VAULT_ROOT / "05_Decisions_Logs" / "LOG.md"
    if log_path.is_file():
        log_txt = log_path.read_text(encoding="utf-8")
        marker = f"## {TODAY} · 全量项目星云知识图谱自动编织"
        if marker not in log_txt:
            entry = (
                f"\n{marker}\n"
                f"- **动作**：`build_full_graph.py` 批量扫描 `<WORKSPACE_ROOT>\\`\n"
                f"- **规模**：覆盖 **{len(projects)} 个项目**、**{len(DOMAINS)} 个领域枢纽**、**{len(mcp_refs)} 个本地 MCP 服务**与跨项目技术栈词条，并生成独立星云网页 `00_Dashboard/knowledge_graph.html`。\n"
            )
            log_path.write_text(log_txt.rstrip() + "\n" + entry, encoding="utf-8")

    n_nodes, n_edges, out_html = build_interactive_html()
    print(f"[OK] Built full Knowledge Graph: {n_nodes} nodes, {n_edges} edges")
    print(f"[OK] Interactive HTML workbench: {out_html}")
    return 0


if __name__ == "__main__":
    sys.exit(main())

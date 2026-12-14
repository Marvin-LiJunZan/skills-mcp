# Skills-MCP 科研与工程工具库

[微信资料整理](docs/weixinskills/README.md) · [文献检索](skills/ccc-literature-scout/SKILL.md) · [科研绘图](skills/ccc-academic-figure-style/SKILL.md) · [研究项目模板](research-project-template/README.md) · [GitHub 原仓库](https://github.com/Marvin-LiJunZan/skills-mcp)

## 课件技能下载

**本课件演示的技能均可在这里下载。** [一键下载完整培训包（含微信安装包和教程）](docs/course/Skills-MCP-training.zip) [按页码查找技能和提示词](docs/course/README.md)　[仅下载 15 项课堂技能](docs/course/course-skills.zip)

课堂技能包含操作步骤、试用提示词和验收样例。微信安装包单独下载。Origin、企业系统和模型服务需要另行安装或授权。

[独立维护的技能与工具](docs/independent-projects.md) 保留上游项目和版本信息。

## 微信技能下载

[Windows 安装包](docs/weixinskills/weixinskills-Windows.zip) · [安装教程](docs/weixinskills/install.pdf) · [安装提示词](docs/weixinskills/install-prompt.txt)

## 用一条提示词试试文献检索

在电脑上下载并解压仓库，用 AI 助手打开含有 skills 文件夹的目录，复制下面这段话。

> 请读取 skills/ccc-literature-scout/SKILL.md，用 OpenAlex 查找 5 篇关于再生骨料混凝土的期刊论文。把题名、年份和 DOI 整理成表，附上原文链接。查不到的字段留空。

点击 DOI 链接，抽查一篇论文的题名和年份。需要配置依赖或访问外部数据源时，先查看技能说明。MCP 服务需要单独配置。

---

# 🚀 Skills & MCP Repository · 实用科研 Skills 与 MCP 超级工具库

<div align="center">

**面向科学研究、学术论文撰写、工程有限元仿真、基金申报与成果转化的 AI Agent 全套技能与 MCP 服务生态**

*A Comprehensive Suite of AI Agent Skills and Model Context Protocol (MCP) Servers for Scientific Research, Academic Writing, Finite Element Simulation, Grant Proposals, and Multimedia Dissemination.*

---

[![GitHub stars](https://img.shields.io/github/stars/Marvin-LiJunZan/skills-mcp?style=social)](https://github.com/Marvin-LiJunZan/skills-mcp)
[![Gitee stars](https://gitee.com/LiJunZan/skills-mcp-public/badge/star.svg?theme=dark)](https://gitee.com/LiJunZan/skills-mcp-public)
[![Skills: 80+](https://img.shields.io/badge/Agent_Skills-80+-success.svg)](#skills)
[![MCP Servers: 11+](https://img.shields.io/badge/MCP_Servers-11+-orange.svg)](#services)
[![Supported Agents](https://img.shields.io/badge/Agents-Claude_Code_|_Antigravity_|_Codex_|_Cursor_|_OpenClaw-purple.svg)](#agents)

**[English](#en)** | **[简体中文](#zh)**

</div>

---

## 📖 目录 / Table of Contents

- [简体中文](#zh)
  - [项目愿景与定位](#overview)
  - [核心架构：双轮驱动](#architecture)
  - [技能全景分类 (Skill Catalog)](#skills)
  - [MCP 服务矩阵 (MCP Servers)](#services)
  - [快速上手 (Quick Start)](#quick-start)
- [English](#en)
  - [Vision & Positioning](#vision)
  - [Dual-Engine Architecture](#architecture-en)
  - [Key Capabilities Overview](#capabilities)
  - [Quick Start Guide](#quick-start-en)
- [支持的 Agent 平台 / Supported Agents](#agents)
- [仓库目录结构 / Repository Structure](#layout)
- [致谢与开源许可 / License](#licenses)

---

<a id="zh"></a>

# 🇨🇳 简体中文

<a id="overview"></a>

## 🌟 项目愿景与定位

本仓库收录课题组用于检索文献、整理数据、制作图表、准备稿件和工程分析的技能与工具。每个技能的 `SKILL.md` 说明任务需要哪些材料、如何执行、怎样核对结果。需要查询数据库或操作外部软件时，再接入相应的脚本或 MCP 服务。

### 按任务找入口

| 想完成的任务 | 从哪里开始 | 输出 |
| --- | --- | --- |
| 为一个课题找文献 | [CCC 文献检索](skills/ccc-literature-scout/SKILL.md) | 按关键词导出 BibTeX 和 CSV 文献矩阵，可筛选期刊论文 |
| 持续跟踪研究方向 | [科研情报系统](research_intelligence/README.md) | 按主题生成每日文献清单、日报和待分析队列 |
| 组织课题材料 | [研究工作流](skills/research-workflow/SKILL.md) · [项目模板](research-project-template/README.md) | 在同一项目中关联研究问题、数据、脚本、图表和稿件 |
| 绘制科研图表、准备投稿稿件 | [CCC 绘图规范](skills/ccc-academic-figure-style/SKILL.md) · [LaTeX 转 Word](skills/tex-to-word-converter/SKILL.md) | 按数据选择图表样式，转换并核对稿件版式 |
| 在浏览器里处理本地文件 | [本地 AI 工作台](browser_bridge/README.md) | 预览文件，通过 Chrome 扩展将选定材料交给 Gemini 处理 |

---

<a id="architecture"></a>

## 🏗️ 核心架构：双轮驱动

本仓库遵循 **“认知方法论（Skills） + 现实物理交互（MCP）”** 的协同设计：

```mermaid
flowchart TD
    subgraph Agent["🤖 AI Coding Agent 大脑 (Claude Code / Antigravity / Codex / Cursor)"]
    end

    subgraph Skills["🧠 Agent Skills 认知与方法论库 (80+ Skills)"]
        S1["全自主睡眠科研 (ARIS / AI-Scientist)"]
        S2["防幻觉文献综述与核验 (Cite-Verify)"]
        S3["顶刊去AI味与反防御写作 (Sepia / Anti-Defensive)"]
        S4["Nature/Elsevier 出版级学术绘图"]
        S5["国家自然科学基金全案 (NSFC Proposal)"]
        S6["公众号/多媒体转化与文档自动剪辑视频"]
    end

    subgraph MCP["🛠️ MCP 外部协议工具服务池 (10+ MCP Servers)"]
        M1["Abaqus 有限元仿真自动化建模与求解"]
        M2["Semantic Scholar / ArXiv 权威学术图谱连接器"]
        M3["COLMAP 摄影测量与三维点云重建"]
        M4["mcp.science 科学计算统一网关"]
    end

    Agent --> Skills
    Agent --> MCP
    MCP --> World["📚 真实学术数据库 / 工业有限元软件 / 操作系统底层"]
```

---

<a id="skills"></a>

## 🎯 技能全景分类 / Skill Catalog

本项目将 80+ 个高质量技能按实际科研与工业流程划分为八大模块：

### 1. 🔬 全自主科研与闭环实验 (Autonomous Research & Experimentation)
* **`auto-research-in-sleep` (ARIS)**: 端到端全自主科研工作流，支持无人值守探索、代码生成、实验桥接与报告合成。
* **`AI-Scientist` & `AI-Scientist-v2`**: 整合 Sakana AI 自动化科学家框架，从 Idea 提出、文献调研、实验设计到撰写初稿一气呵成。
* **`AgentLaboratory`**: 自主科学研究协同实验室，多 Agent 扮演 PI、博士后、初级研究员协同攻关。
* **`karpathy-autoresearch`**: 基于极简心智模型的自主研究迭代循环。
* **`autora`**: 经验法则与科学规律自动化探索框架。
* **`research-workflow` & `research-project-template`**: 规范化的计算科研证据链闭环工程模板（`claim → method → data → code → result → figure → manuscript`）。
* **`tabular-ml-master`**: 生产级表格机器学习大师工作流（LightGBM, XGBoost, CatBoost, TabPFN, AutoGluon, Optuna, SHAP 解释）。

### 2. 📚 文献深度挖掘、RAG 与防幻觉核验 (Literature & Citation Verification)
* **`ccc-literature-scout`**: 自动化大规模学术文献雷达，跨 25+ 权威数据库自动化检索、全摘要提取、BibTeX 去重与矩阵综合。
* **`Deep-Research-skills`**: 针对复杂主题的深度学术证据调研与综述报告生成。
* **`cite-verify` / `reference-checker`**: 严格核验引文真实性、DOI 有效性、发表年份与引证因果逻辑，彻底粉碎“AI 虚构文献”。
* **`paper-rag` / `PaperNotes` / `PaperPilot-skills`**: 本地论文库向量 RAG 检索、精准段落溯源与精读笔记整理。
* **`stanford-storm`**: 基于斯坦福 STORM 知识检索与长篇结构化综述自动化构建体系。
* **`arxiv-digest` / `survey-builder`**: 每日最新预印本雷达监控与领域综述生成器。

### 3. ✍️ 顶级学术论文写作、去“AI味”与高保真排版 (Manuscript & De-AI)

以下两张图来自 LaTeX 转 Word 工具的示例文档。点击预览可打开对应的 DOCX，检查表格、子图和题注的排版。

| Word 三线表 | 四幅子图的组合排版 |
| --- | --- |
| [![Word 示例页面中的三线表与表注](skills/tex-to-word-converter/demo_output/preview_three_line_table.png)](skills/tex-to-word-converter/demo_output/Publication_Grade_Three_Line_Table_Demo.docx) | [![按两行两列排版的四幅曲线图](skills/tex-to-word-converter/demo_output/preview_2x2_subfigures.png)](skills/tex-to-word-converter/demo_output/Publication_Grade_2x2_Subfigures_Demo.docx) |

* **`anti-defensive-writing`**: 破除学术“防御性写作”，消除过度免责、心虚词汇与流水账叙事，建立自信有力的顶刊成果发布会式论述。
* **`human-writing` / `humanizer` / `humanizer-zh` / `sepia`**: 深度清洗 "delve into", "pave the way", "vital role" 等高频 AI 套话，还原地道英语与母语级学者表达；`humanizer-zh` 升级内置**“中文学术论文去 AI 味 15 阶实战规范（导师圈红字专项治理）”**，重点整治机械三连排比、空洞修辞、万能连接词与心虚被动句。
* **`PaperSpine`**: 论文逻辑脊椎骨架构建，确保从 Abstract 到 Conclusion 全文因果闭环。
* **`supervisor-skills`**:
  * `tech-paper-template`: 工科/计算机领域技术论文 6 步黄金思考模板。
  * `benchmark-paper-template`: 评测与 Benchmark 论文 5 支柱构建框架。
  * `intro-drafter`: 顶刊 Introduction 6 段式渐进论述生成器。
  * `idea-evaluator`: 五维度（更高、更快、更强、更省、更广）审稿人视角科研创意评估。
* **`nature-skills` & `ccc-author-guide`**: Nature / Elsevier CCC 期刊权威投稿指南与技术合规审查清单。
* **`latex-document-skill`**: 专业 LaTeX 宏包协调、公式美化与编译报错自动排查修复。
* **`tex-to-word-converter`**: 高保真 LaTeX 转换 Word（.docx），精准保留三线表、矢量公式与动态交叉引用。
* **`ccc-paper-converter`**: 借助 GPU 多引擎（MinerU / Docling）将 PDF 论文逆向解析为带公式与表格的高保真 Markdown。

### 4. 📊 出版级学术图表设计与可视化 (Scientific Visualization)

**Vivid 绘图工作台**可以按任务、数据特征或图形名称筛选模板。下图是本地工作台的实际界面，左侧选择图表类别，中间预览图形，再进入模板替换数据。[Vivid 项目与工作台说明](https://github.com/yjz211/vivid-illustration-skill)

[![Vivid 绘图工作台，可按类型浏览图表，预览环形分组柱状图、雷达山脊图和三维分组柱状图](docs/images/vivid-workbench.jpg)](docs/images/vivid-workbench.jpg)

| 预测值与实测值吻合得怎样？ | 哪些特征之间的交互较强？ |
| --- | --- |
| ![抗压强度实测值与预测值散点图，边缘展示训练集和测试集的分布](skills/ccc-academic-figure-style/parity_with_marginals_standard.png) | ![SHAP 特征交互网络，节点表示特征，连线表示特征间的交互](skills/ccc-academic-figure-style/references/shap-interaction-network-single.png) |
| 对照 1∶1 线检查预测偏差，再比较训练集与测试集的分布。 | 从节点之间的连线辨认交互较强的特征组合。 |

* **`academic-figure-skill` / `nature-figure`**: 严格遵循 Nature / Science 规范的多面板复合矢量图（PDF/SVG/600+ DPI TIFF）生成。
* **`ccc-academic-figure-style`**: 蓝金/红蓝学术配色、白心柱状图、3D 体素一致性配色方案规范。
* **`scipilot-figure-skill`**: 图表严谨性自检（色盲友好度、防误导双Y轴拦截、离群值真实分布呈现）。
* **`mermaid-charts` / `roughjs-design`**: 交互式流程图、概念手绘草图与系统架构图生成。

### 5. 🏛️ 国家基金申报与企业研发管理 (Grant Writing & R&D Management)

工程研发项目在不同阶段使用不同的交付文档。下图对应仓库的[工程研发申报与验收模板](skills/engineering-grant-reporting/templates/word/)。

```mermaid
flowchart LR
    A["立项申报<br/>项目申报书"] --> B["中期检查<br/>进展情况表"]
    B --> C["成果归档<br/>成果与知识产权核验表"]
    C --> D["结题验收<br/>验收申请表与材料汇编"]
```

* **`nsfc-proposal`**: 2026 最新国家自然科学基金全流程申报工作流（青年/面上/优青/杰青）。
* **`fund-background-writer` / `fund-literature-review-writer`**: 立项依据、战略需求与国内外研究现状文献评述撰写。
* **`fund-research-content-writer` / `fund-technical-route-writer`**: 关键科学问题凝练、技术路线图设计与创新特色提炼。
* **`k2f` / `k2f-grant-proposal`**: 面向国际顶级科研基金（NIH / NSF / DARPA）的高说服力提案引擎。
* **`engineering-grant-reporting`**: 央企重大工程研发科技项目申报、中期检查、结题验收及十卷册合规审查系统。
* **`rd-attendance-salary-allocator` / `rd-multisource-payroll-allocator`**: 公开版提供人工费复核步骤与验收示例。
* **`scan-project-merger`**: 工程研发档案扫描件批量旋转、校正与目录化智能合并。

### 6. ⚙️ 工业仿真、三维视觉与量化分析 (Engineering & Quant)
* **`abaqus-mcp` / `abaqus-mcp-server`**: Abaqus 脚本自动化建模、材料本构定义、网格划分、作业提交与应力场数据提取。
* **`colmap-4.0.3`**: 运动恢复结构（SfM）与高精度三维点云稠密重建。
* **`quant-trading-skills`**: 经典量化与算法交易专家系统（石川《因子投资》、Chan《量化交易》、丁鹏《量化投资》核心方法论）。
* **`industry-trend-score-skill` / `thsfund` / `hithink-finance`**: 同花顺行业趋势打分、基金轮动策略与财务数据透视。

### 7. 🎬 多媒体转化、微信公众号矩阵与文档自动化剪辑 (Media & Dissemination)
* **微信公众号全案生产套件 (Baoyu Suite & Local)**:
  * `baoyu-markdown-to-html`: Markdown 转换为符合微信公众号规则的内联样式 HTML，普通外链自动转底部引用。
  * `baoyu-post-to-wechat`: 通过官方 API 或 Chrome CDP 自动化推送内容至公众号草稿箱。
  * `baoyu-article-illustrator` / `baoyu-infographic`: 文章智能配图与 21 种版式的高密度知识信息大图。
  * `baoyu-xhs-images`: 一键生成小红书/微信图文卡片。
  * `微信公众号运营` (`wechat-oa-weizhu`): 8 选 1 爆款标题、文风硬规则、蓝金 HTML 无头渲染配图模板。
* **文档自动视频生成与剪辑 (HyperFrames & Local)**:
  * `product-launch-video`: 根据软件使用文档、README 或产品功能自动生成 Remotion 代码级产品演示短视频。
  * `ai-video-producer`: 教程文档提炼 → TTS 声音克隆配音 → 录屏素材对齐 → Whisper 自动打轴压制视频。
  * `remotion-to-hyperframes` / `general-video`: Remotion 动画视频转换与自由镜头混剪。

### 8. 🧰 Agent 生态增强与跨平台协作 (Meta-Skills & Orchestration)
* **`find-skills`**: Vercel 官方技能发现与安装包管理器（对接 [skills.sh](https://skills.sh/)，支持对话中自主发现与安装新工具）。
* **`grill-me` / `grill-with-docs` / `grilling`**: 模拟严苛的学术评审专家，对设计方案进行连环追问与边界压力测试。
* **`handoff` / `claude-handoff`**: 跨会话上下文无缝交接，防长上下文衰退与断点续传。
* **`paper-ppt` / `ppt-master` / `guizang-ppt-skill`**: 学术论文一键抽取图表，生成 6–10 页高质学术答辩/组会 PPT。
* **`patent-disclosure-skill`**: 将技术成果创新点一键转换为标准专利交底书。

---

<a id="services"></a>

## 🔌 MCP 服务矩阵 / MCP Servers

| 入口 | 用途 | 运行条件 |
| --- | --- | --- |
| [Scholar Studio MCP](mcp/scholar-studio-mcp/) | 论文检索、期刊查询、翻译与文档处理 | 按所用功能配置检索或转换服务 |
| [Everything Search MCP](mcp/everything-search-mcp/README.md) | 按项目或类型检索本地文件 | 依赖独立 ResearchOS 工作台的 `hub/everything_engine.py`，使用 Everything 索引还需相应 Windows 服务 |
| [Multi-Model Swarm](mcp/multi-model-swarm/mcp_server.py) | 并行分发任务，汇总多个模型的评议 | Python、`aiohttp` 和可用的本地模型路由服务 |
| [工程与学术检索工具](mcp/) | Abaqus、Semantic Scholar、arXiv 和 Windows 桌面自动化等集成 | 部分条目仅记录上游 Git 提交，使用时需取得相应源码，按上游说明配置软件和依赖 |
| [知网与 CAJ 工具](mcp_servers/) | 中文文献检索和 CAJ 文件转换 | 两个条目均为独立仓库引用。参见[配置教程](CNKI_文献检索与自动化下载配置教程.md) |

---

<a id="quick-start"></a>

## ⚡ 快速上手 / Quick Start

在装有 Git 和 Python 的环境中运行以下命令。第三行会列出检索参数，可用于检查本地入口。

```bash
git clone --branch main https://gitee.com/LiJunZan/skills-mcp-public.git
cd skills-mcp-public
python skills/ccc-literature-scout/ccc_literature_tool.py stage1-fetch --help
```

以下示例在 OpenAlex 检索再生骨料混凝土的期刊论文。运行后，在 `literature_out/bib_by_keyword/` 查看按关键词保存的 BibTeX 和 CSV。实际返回条数取决于数据源与筛选条件。

```bash
python skills/ccc-literature-scout/ccc_literature_tool.py stage1-fetch --keywords "recycled aggregate concrete" --sources openalex --journal-only --limit 5 --output-dir literature_out
```

**在智能体中使用。** 可以直接告诉助手：“读取 `skills/ccc-literature-scout/SKILL.md`，检索再生骨料混凝土相关期刊论文，按关键词整理题录与 DOI。”需要重复使用时，可将包含 `SKILL.md` 的整个目录复制或链接到客户端的技能目录。MCP 服务则按上表选择并单独配置。

---

<a id="en"></a>

# 🌐 English

<a id="vision"></a>

## 🎯 Vision & Positioning

This repository collects workflows and tools for literature searches, scientific figures, manuscript preparation, and engineering analysis. Skills describe the inputs, procedure, and checks for each task. Python scripts and MCP servers connect those tasks to databases, local files, and engineering software.

Start with the [literature scout](skills/ccc-literature-scout/SKILL.md) for a one-off search or the [research intelligence pipeline](research_intelligence/README.md) for recurring topic monitoring. The [local browser workspace](browser_bridge/README.md) previews files and pairs with a Chrome extension. The [research workflow](skills/research-workflow/SKILL.md) and [project template](research-project-template/README.md) organize the data, code, and figures behind a manuscript.

---

<a id="architecture-en"></a>

## 🏛️ Dual-Engine Architecture

```
                  ┌─────────────────────────────────────┐
                  │          AI Coding Agent            │
                  │  (Claude Code / Antigravity / Cursor)│
                  └──────────────────┬──────────────────┘
                                     │
           ┌─────────────────────────┴─────────────────────────┐
           ▼                                                   ▼
┌──────────────────────────────────────┐    ┌──────────────────────────────────────┐
│        Skills Layer (80+)            │    │         MCP Server Layer (10+)       │
│  - Methodology & Rigorous Standards  │    │  - Real-World Protocol Interfaces    │
│  - Anti-Defensive & De-AI Writing    │    │  - Abaqus FEA Automated Modeling     │
│  - Reproducible Evidence Workflow    │    │  - Semantic Scholar & ArXiv Graphs   │
│  - Grant Proposals (NSFC & NIH/NSF)  │    │  - COLMAP 3D Photogrammetry          │
└──────────────────────────────────────┘    └──────────────────────────────────────┘
```

---

<a id="capabilities"></a>

## 📦 Key Capabilities Overview

1. **Autonomous Research Loop**:
   - `auto-research-in-sleep` (ARIS), `AI-Scientist`, `AgentLaboratory`, `karpathy-autoresearch`, and `tabular-ml-master`.
2. **Anti-Hallucination & Literature Verification**:
   - `cite-verify`, `reference-checker`, `ccc-literature-scout`, `Deep-Research-skills`, and `stanford-storm`.
3. **Publication-Grade Writing & Humanization**:
   - `anti-defensive-writing` (eliminating defensive tone), `human-writing`, `humanizer-zh` (15-step academic de-AI guidelines), `sepia`, `PaperSpine`, `nature-skills`, `latex-document-skill`, and `tex-to-word-converter`.
4. **Scientific Visualization**:
   - `academic-figure-skill`, `nature-figure`, and `ccc-academic-figure-style` (white-center bar charts, red-blue heatmaps, 3D volumetric consistency).
5. **National Grants & Enterprise R&D**:
   - `nsfc-proposal` (2026 Chinese National Natural Science Foundation), `k2f` (NIH/NSF), `engineering-grant-reporting`, and `rd-attendance-salary-allocator`.
6. **Industrial Simulation & Quantitative Finance**:
   - `abaqus-mcp` (Finite Element Analysis automation), `windows-mcp` (Windows desktop automation), `colmap-4.0.3` (3D point cloud reconstruction), and `quant-trading-skills`.
7. **Multimedia & Automated Video Editing**:
   - `baoyu-skills` (WeChat Official Account full-pipeline publishing, infographics, and cards) and `product-launch-video` / `ai-video-producer` (generating Remotion & TTS video tutorials directly from documentation).
8. **Agent Collaboration & Meta-Skills**:
   - `find-skills` (dynamic skill discovery via skills.sh), `grill-me` (relentless design tree stress-testing), and `handoff` (lossless cross-session context transition).

---

<a id="quick-start-en"></a>

## 🚀 Quick Start Guide

Clone the GitHub `main` branch and run the commands in the [quick start](#quick-start). The example queries OpenAlex for journal articles and saves BibTeX and CSV files for each keyword. To use a skill with an assistant, open the directory's `SKILL.md` or install the directory in your client. See the [service table](#services) for local dependencies and entries that point to upstream repositories.

---

<a id="agents"></a>

## 💻 支持的 Agent 平台 / Supported Agents

支持技能目录的客户端可加载单项技能，其他助手也可以直接读取对应的 `SKILL.md`。接入 MCP 时，使用所选客户端的配置格式，并先确认所需服务可以在本地启动。

---

<a id="layout"></a>

## 📂 仓库目录结构 / Repository Structure

| 路径 | 用途 |
| --- | --- |
| [skills/](skills/) | 科研、写作、绘图、工程与多媒体技能 |
| [mcp/](mcp/) · [mcp_servers/](mcp_servers/) | MCP 服务、工程工具与上游仓库引用 |
| [research_intelligence/](research_intelligence/) | 研究主题配置和文献监测脚本 |
| [browser_bridge/](browser_bridge/) | 本地工作台与 Chrome 扩展 |
| [research/](research/) | 技能评估、基准样例和研究原型 |
| [research-project-template/](research-project-template/) | 新课题的目录与配置模板 |
| [dist/](dist/) | 部分 CCC 技能的分发副本 |

---

<a id="licenses"></a>

## 📜 致谢与开源许可 / License

* 使用或分发某个组件时，请以组件目录或对应上游仓库的许可文件为准。
* 部分集成的子模块（如 Sakana AI `AI-Scientist`、Vercel `find-skills`、宝玉 `baoyu-skills`、HeyGen `hyperframes` 等）版权属于各原作者，请在使用时遵守各自对应的开源协议。

---

<div align="center">

**Built with ❤️ for global researchers, engineers, and AI developers.**

*Created & Curated by [Junzan Li (Marvin-LiJunZan)](https://github.com/Marvin-LiJunZan)*

⭐ 如果这个项目对你的科研、工程或工作有所帮助，欢迎在 GitHub / Gitee 点个 Star 支持！

</div>

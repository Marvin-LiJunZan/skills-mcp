---
name: ccc-literature-scout
description: Search Web of Science and OpenAlex, deduplicate DOI records, retrieve entitled Elsevier full-text XML or PDF, render XML as Markdown, and synthesize the literature.
---

# CCC Literature Scout & Introduction Synthesizer (V2.0 - Massive Scale)

A specialized academic skill for **large-scale literature retrieval (up to 1000 papers per keyword)**, **per-keyword `.bib` generation with full abstracts**, **multi-bib deduplication and synthesis**, and **publication-grade 5-stage Introduction drafting** (Nature / Elsevier / IEEE style).

---

## 🌟 Two-Stage Systematic Architecture

```
[User Keywords: KW1, KW2, KW3...]
               │
               ▼
┌────────────────────────────────────────────────────────────────────────┐
│ STAGE 1: Massive-Scale Multi-Source Literature Retrieval               │
│ - OpenAlex (250M+ Works, Inverted-Index Abstract Reconstruction)       │
│ - Web of Science Clarivate API (Starter / Expanded API)                │
│ - Campus WoS Batch Exports (.ciw, .txt, .bib, .ris folder)             │
│ - arXiv & Crossref API Enrichment                                      │
│                                                                        │
│ OUTPUT per Keyword:                                                    │
│ ├── bib_by_keyword/01_<keyword1>.bib (up to 1000 entries with abstracts)│
│ ├── bib_by_keyword/01_<keyword1>_matrix.csv                            │
│ ├── bib_by_keyword/02_<keyword2>.bib (up to 1000 entries with abstracts)│
│ └── bib_by_keyword/02_<keyword2>_matrix.csv                            │
└────────────────────────────────────────────────────────────────────────┘
               │
               ▼
┌────────────────────────────────────────────────────────────────────────┐
│ STAGE 2: Deep Cross-Corpus Synthesis & Introduction Generation         │
│ - Ingest all keyword bib files into a unified corpus                   │
│ - Multi-level deduplication (DOI, Title cosine, arXiv mapping)         │
│ - Timeline evolution & Landmark citation ranking                       │
│ - Thematic clustering into methodological streams                      │
│                                                                        │
│ OUTPUT Master Artifacts:                                               │
│ ├── master_unified_references.bib (Clean, deduplicated master library) │
│ ├── master_literature_matrix.csv (Excel-ready analysis spreadsheet)   │
│ ├── master_literature_synthesis.md (Trend report & landmark ranking)   │
│ ├── introduction_draft.tex (Publication-grade LaTeX with \cite{...})   │
│ └── introduction_draft.md (Markdown draft for fast reading)            │
└────────────────────────────────────────────────────────────────────────┘
```

---

## 🛠️ CLI Quick Start & Commands

The tool is located at:
`skills/ccc-literature-scout/ccc_literature_tool.py`

### ScienceDirect 正文与 Markdown

用户要求检索后获取正文或转 Markdown 时，给原来的 `stage1-fetch` 或 `pipeline` 增加 `--elsevier-fulltext`。要求期刊 PDF 时用 `--elsevier-pdf`，同时获取 XML、Markdown 和可用的出版商 PDF。关键词、年份、WoS 检索和原有题录导出方式照常使用。

```powershell
python skills/ccc-literature-scout/ccc_literature_tool.py stage1-fetch --keywords "rock mass classification" --journal-only --limit 10 --elsevier-fulltext -o ./literature_out
python skills/ccc-literature-scout/ccc_literature_tool.py elsevier-fulltext --matrix ./literature_out/master_literature_matrix.csv --pdf -o ./elsevier_fulltext
python skills/ccc-literature-scout/ccc_literature_tool.py elsevier-fulltext --doi 10.1016/j.jrmge.2022.10.004 -o ./elsevier_fulltext
```

读取用户环境变量 `ELSEVIER_API_KEY`。Windows 已打开的终端也可读取当前用户注册表中的该变量。由 Elsevier 的 Article Retrieval API 按 DOI 返回当前机构有权访问的内容。批次按 DOI 去重，每篇保存原始 XML、从正文生成的 Markdown 和按需请求的 PDF。Markdown 的行内公式使用 `$...$`，独立公式使用单独成行的 `$$`，有编号的公式保留原编号。正文和表格中的上下标使用 Unicode 或行内公式。所有表格均使用 Markdown 竖线语法，合并单元格在对应行列展开，多层列标题按层级合并。转换 MathML 需要 Pandoc，可使用系统中的 `pandoc` 或当前 Python 环境的 `pypandoc-binary`。已有原始 XML 时再次处理同一 DOI 会在本地重新生成 Markdown。

图片默认随全文下载。按出版商的图件标识选择原始文件或高分辨率版本，核对大小和像素尺寸，把原文件存入同篇论文的 `figures/`。Markdown 以相对路径嵌图并保留图注，正文引用的图跟在首次引用的段落之后。复制到其他设备时一并复制 `article.md` 和 `figures/`。出版商只提供缩略图、缺少原图或下载失败时，会在正文末尾和批次清单中列出待补图号。栅格图像校验使用 Pillow。

搜索模式写入输出目录的 `elsevier_fulltext/`，独立命令直接写到 `-o` 指定的目录。每次调用的 `manifest.csv` 列出逐篇状态及文件路径。仅返回题录时记录原因。PDF 使用 PyMuPDF 验证可打开、页数和 DOI；单页响应标记为待核，XML 可以独立成功。遇到限流（HTTP 429）或服务明确报告密钥无效时会把剩余 DOI 标记为待处理。恢复后用同一矩阵和输出目录重跑即可复用已保存的全文。将 PDF 回填 Zotero 前仍要核对首页题名、作者与原条目。

### 1. Full End-to-End Pipeline (Stage 1 + Stage 2)

Downloads up to 1000 papers with abstracts for each keyword, exports separate keyword bib files, and generates the unified introduction:

```bash
# English journal mode (Elsevier / Nature / IEEE)
python skills/ccc-literature-scout/ccc_literature_tool.py pipeline \
  --keywords "implicit neural representations microstructure" "porous media transport permeability" "multigrid defect correction" \
  --topic "Implicit Neural Microstructure Representation for Multiscale Transport" \
  --method-name "the proposed hierarchical implicit framework" \
  --limit 1000 \
  --output-dir ./literature_project \
  --lang en
```

```bash
# Chinese manuscript mode (中文期刊 / 博士论文引言)
python skills/ccc-literature-scout/ccc_literature_tool.py pipeline \
  --keywords "水泥基材料 微观结构 传输性能" "隐式神经表征 偏微分方程求解" \
  --topic "基于分层隐式神经表征的水泥基材料多尺度传输建模" \
  --method-name "分层隐式连续表征与缺陷修正物理求解器" \
  --limit 1000 \
  --output-dir ./literature_project_zh \
  --lang zh
```

### 2. Stage 1 ONLY: Batch Retrieval (1 Bib per Keyword)

```bash
python skills/ccc-literature-scout/ccc_literature_tool.py stage1-fetch \
  --keywords "deep learning fluid dynamics" "physics informed neural networks" \
  --limit 1000 \
  --output-dir ./stage1_data
```

### 3. Stage 2 ONLY: Synthesize Existing `.bib` Directory into Introduction

```bash
python skills/ccc-literature-scout/ccc_literature_tool.py stage2-synthesize \
  --bib-dir ./stage1_data/bib_by_keyword \
  --topic "Physics-informed neural networks for fluid dynamics" \
  --method-name "our conservative PINN architecture" \
  --output-dir ./stage2_output \
  --lang en
```

### 4. Direct Web of Science Clarivate API or Campus Export Ingestion

* **If you have a Web of Science API Key**:
  ```bash
  python ccc_literature_tool.py pipeline --keywords "..." --topic "..." --wos-api-key "YOUR_KEY"
  ```
* **If you have a folder of exported `.ciw`, `.txt`, `.bib` files from campus WoS**:
  ```bash
  python ccc_literature_tool.py pipeline --keywords "..." --topic "..." --wos-dir ./campus_wos_downloads
  ```

---

## 📂 Output Artifacts Directory Structure

```
literature_project/
├── bib_by_keyword/
│   ├── 01_implicit_neural_representations_microstructure.bib      (1000 entries with abstracts)
│   ├── 01_implicit_neural_representations_microstructure_matrix.csv
│   ├── 02_porous_media_transport_permeability.bib                 (1000 entries with abstracts)
│   ├── 02_porous_media_transport_permeability_matrix.csv
│   ├── 03_multigrid_defect_correction.bib                         (1000 entries with abstracts)
│   └── 03_multigrid_defect_correction_matrix.csv
├── master_unified_references.bib                                  (Deduplicated master bib)
├── master_literature_matrix.csv                                   (Excel-ready master matrix)
├── master_literature_corpus.json                                  (Structured JSON corpus)
├── master_literature_synthesis.md                                 (Timeline & landmark report)
├── introduction_draft.tex                                         (5-stage publication LaTeX)
└── introduction_draft.md                                          (Markdown preview)
```

---

## 🇨🇳 中国知网 (CNKI) 与高校认证检索集成

本技能已正式集成中国知网（CNKI）检索模块与高校购买权限（如广东工业大学 GDUT 统一认证），支持一框检索、高级专业检索式与中文硕博士学位论文/期刊元数据抓取：

- **详细使用指南**：[docs/cnki_integration_guide.md](docs/cnki_integration_guide.md)
- **本地环境入口**：C:\AI_projects\skills_mcp\python\envs\ccc-docling\Scripts\cnki-mcp.exe
- **支持语法**：	ool search <关键词>, --advanced <专业检索式>, --journal <期刊名>

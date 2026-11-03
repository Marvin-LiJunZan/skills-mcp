---
name: scholar-studio-workspace
description: 全功能科研写作与文献管理工作台 (替代 Zotero)。支持在 VS Code 中按项目文件夹管理文献 (literature/)、检索 Web of Science/OpenAlex/arXiv 并显示中科院分区/JCR/影响因子、右键 PDF 双语翻译 (走 8317 CLI Proxy 网关 + PDF2zh)、MinerU 深度 OCR 提取公式与实验表、维护文献阅读进度看板 (reading_tracker.md)，以及 LaTeX/Markdown 与出版级期刊 Word (.docx) 双向互转与合规审查。
---

# Junzan Scholar Studio (全功能科研工作台 Skill & MCP)

当用户需要**检索文献、查询中科院/JCR分区、翻译论文 PDF、提取 PDF 公式与实验表格、管理项目文献阅读进度，或将 LaTeX/Markdown 转为期刊级 Word (`.docx`)** 时，直接调用统一引擎 `mcp/scholar-studio-mcp/scholar_engine.py`（或同名 MCP Tools）。

## 1. 核心命令速查 (CLI)

统一使用项目内置 Python 环境执行：
```powershell
& "C:\JunzanLi_project\skills_mcp\python\miniconda3\python.exe" "C:\JunzanLi_project\skills_mcp\mcp\scholar-studio-mcp\scholar_engine.py" <subcommand> [options]
```

### (1) 检索文献并获取中科院分区 / JCR / 影响因子 / BibTeX
```powershell
& "C:\JunzanLi_project\skills_mcp\python\miniconda3\python.exe" "C:\JunzanLi_project\skills_mcp\mcp\scholar-studio-mcp\scholar_engine.py" search --query "tunnel point cloud segmentation" --limit 10 --year-from 2022 --only-top
```

### (2) 查询期刊中科院分区与影响因子
```powershell
& "C:\JunzanLi_project\skills_mcp\python\miniconda3\python.exe" "C:\JunzanLi_project\skills_mcp\mcp\scholar-studio-mcp\scholar_engine.py" rank --journal "Automation in Construction"
```

### (3) 将本地 PDF 识别 DOI、匹配分区并归档入项目文献库 (`literature/`)
```powershell
& "C:\JunzanLi_project\skills_mcp\python\miniconda3\python.exe" "C:\JunzanLi_project\skills_mcp\mcp\scholar-studio-mcp\scholar_engine.py" ingest-pdf --pdf "path/to/paper.pdf" --project "path/to/project"
```

### (4) 更新文献阅读进度 (`0~100%`) 与核心阅读笔记
```powershell
& "C:\JunzanLi_project\skills_mcp\python\miniconda3\python.exe" "C:\JunzanLi_project\skills_mcp\mcp\scholar-studio-mcp\scholar_engine.py" progress --project "path/to/project" --id "Wang2025Automated" --status deep --progress 75 --notes "核心贡献：提出GuSAC与TMatch算法"
```

### (5) 论文 PDF 双语翻译（走本地 `127.0.0.1:8317` CLI Proxy API + `PDF2zh`）
```powershell
& "C:\JunzanLi_project\skills_mcp\python\miniconda3\python.exe" "C:\JunzanLi_project\skills_mcp\mcp\scholar-studio-mcp\scholar_engine.py" translate-pdf --pdf "path/to/paper.pdf" --project "path/to/project" --mode auto
```

### (6) 论文 PDF 深度 OCR、公式还原与高清图表提取
```powershell
& "C:\JunzanLi_project\skills_mcp\python\miniconda3\python.exe" "C:\JunzanLi_project\skills_mcp\mcp\scholar-studio-mcp\scholar_engine.py" ocr-pdf --pdf "path/to/paper.pdf" --project "path/to/project"
```

### (7) LaTeX / Markdown 导出为出版级期刊 Word (`.docx`)
支持模板：`elsevier`、`asce`、`cg` (Computers and Geotechnics)、`landslides`、`ieee`、`springer`、`chinese` (GB/T 7714 中文核心)。
```powershell
& "C:\JunzanLi_project\skills_mcp\python\miniconda3\python.exe" "C:\JunzanLi_project\skills_mcp\mcp\scholar-studio-mcp\scholar_engine.py" to-word --source "path/to/manuscript.tex" --template elsevier
```

### (8) Word (`.docx`) 期刊合规审查或反向提取为 Markdown
```powershell
& "C:\JunzanLi_project\skills_mcp\python\miniconda3\python.exe" "C:\JunzanLi_project\skills_mcp\mcp\scholar-studio-mcp\scholar_engine.py" word-tool --docx "path/to/manuscript.docx" --action audit
```

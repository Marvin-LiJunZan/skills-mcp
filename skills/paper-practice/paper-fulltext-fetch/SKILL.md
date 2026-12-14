---
name: paper-fulltext-fetch
description: 为给定题录查找可用全文，校验下载的 PDF 与原条目对应。
---

# 获取并核对全文

**从这里开始**　入库清单、DOI 或 Zotero 键；现有附件路径也可。

ScienceDirect 条目可从仓库根运行 `python skills/ccc-literature-scout/ccc_literature_tool.py elsevier-fulltext --doi <DOI> --pdf -o <输出目录>`。批量用 `--matrix <含 DOI 列的 CSV>`。工具通过 `ELSEVIER_API_KEY` 请求机构可访问的出版商 PDF 与 XML，并将正文转为 Markdown。用清单区分已取得的格式，按下列步骤核对 PDF 后再挂到原条目。

1. 优先复用原条目可读附件。再找出版社开放全文、机构仓储或已授权馆藏入口，中文条目可接既有 CNKI 正常访问流程。下载来源及版本分别记账。

2. 检查文件能由 PDF 解析器打开，排查伪装成 PDF 的登录页；从首页题名、作者、DOI 检查身份。单独标识补充材料、译稿、作者接受稿。

3. 按内容哈希避免重复保存。交付 paper_id、附件键/路径、来源 URL、版本、哈希和状态。缺全文、访问受限或身份不符均可续查；筛选集合仍保留。

**交付**　PDF 附件与逐条获取状态。

## 来源与具体取用

- [nature-downloader](../../../skills/nature-skills-upstream/skills/nature-downloader/SKILL.md)：开放获取与授权馆藏的查找次序。
- [README.md](../../../research_intelligence/README.md)：已有本地 PDF 库和下载记录。
- [pyzotero](../../../skills/scientific-agent-skills/skills/pyzotero/SKILL.md)：匹配父条目及既有附件。

本机 Codex 使用目录联接加载本入口。要访问相对路径或运行仓库自带工具，先定位仓库内的本文件；本机仓库根为 `C:/AI_projects/skills_mcp`。

---
name: corpus-trend-analysis
description: 对指定专题文献集合做可回查的年度、方法和验证场景统计。适用于文献趋势、方法谱系、文献计量和证据缺口，不要求先运行图库技能。
---

# 专题文献趋势分析

先确认要分析的总体。用户给 Zotero 集合、WoS/CNKI 导出或 CCC 检索矩阵时，分别记录来源、检索截止日和入选条件。已有专题集合可直接分析。检索所得、能读到全文、已完成编码的篇数分别报出。按用户选定版本核对中科院一区/二区、JCR 或中文核心，缺全文的题录仍可计入出版趋势。

- **出版趋势**：用 `ccc-literature-scout` 的矩阵（DOI/BibKey、Year）或普通 CSV（paper_id、year）运行附带脚本。处理同一论文的 DOI 别名、会议/期刊扩展版、在线与正式发表年冲突后再计数。保留筛选记录。
- **方法趋势**：围绕研究问题逐篇从全文编码。每个“论文 × 方法 × 验证场景”记录 `paper_id,method,setting,locator`。定位写 PDF 页码、章节、表号或图号。把“训练用合成图、测试用真实图”记到对应实验，区分作者评测和相关工作。未确认留在待审表。一起记录数据集、指标、样本单位，便于复核。正文能说明、摘要看不出的判断必须回全文。
- **领域关系图**：需要关键词共现或文献耦合时，采用 [计量方法与工具](references/sources.md) 中的 bibliometrix；先核对导出文件的关键词或被引文献字段覆盖率。小集合适合逐篇展示方法与证据。
- 报告计数、分母及支持该项的论文。多个方法或场景允许同篇进入多个格子，汇总时按论文去重。把待验证的问题与其支持和反例交给已有的 `paper-novelty-design` 或 `light-idea-critique`。

从本 skill 目录运行，省略 --evidence 可单做年度统计：

```powershell
python scripts/summarize.py --papers papers.csv --evidence reviewed_evidence.csv --out trend
python scripts/summarize.py --catalog "<语料目录>/catalog.jsonl" --collection "<集合完整路径或键>" --out trend
```

结果为 annual.csv、methods.csv。每行可回溯到 paper_ids。脚本统计用户提供的集合；若集合仅涵盖现有附件，报告中明确这个覆盖范围。

---
name: paper-topic-search
description: 给定研究对象、问题和年份，检索中英文文献，交付保留检索过程的候选题录。
---

# 中英文文献检索

**从这里开始**　研究问题、年份范围、种子论文或指定期刊；已有 WoS 导出也可开始。

1. 把研究对象、方法、输出量拆成检索概念，为每组写中英文同义词。用一篇已知相关文献检验检索式能否召回；检索式若过窄，记录改单前后的返回量。

2. 用 CCC 的 stage1-fetch 或既有 WoS 导出获取外文题录；中文用 cnki-search 按主题、篇名、作者或刊名组合。若需扩大覆盖再用 OpenAlex，并保留实际提供记录的数据库。逐个查询记录时间、命中数、导出限制与数量。

3. 交付 candidates.csv 和检索日志。保留原题、年份、刊名、ISSN、DOI/数据库标识、检索式编号和来源链接。只有题录也保留，缺失附件另记。

**交付**　候选题录和可复跑的双语检索式。

从仓库根运行 `python skills/ccc-literature-scout/ccc_literature_tool.py stage1-fetch --help` 可核对本机参数；指定 WoS 时查日志确认实际数据源，记录降级到 OpenAlex 的批次。

要求检索并取全文时，在同一个 WoS 命令上加 `--elsevier-fulltext`，按去重后的 DOI 获取 ScienceDirect XML 并转为 Markdown。需要期刊 PDF 时用 `--elsevier-pdf`。已有含 DOI 的检索矩阵可直接交给 `elsevier-fulltext --matrix`，逐篇结果见输出目录的 `manifest.csv`。

## 来源与具体取用

- [ccc-literature-scout](../../../skills/ccc-literature-scout/SKILL.md)：批量关键词、WoS 导出与逐词题录矩阵。
- [cnki-search](../../../mcp_servers/cnki-mcp/plugins/skills/cnki-search/SKILL.md)：中文字段组合与结果分页。
- [light-literature-search](../../../skills/Light-skills/skills/light-literature-search/SKILL.md)：用代表论文补查经典和近期方法。

本机 Codex 使用目录联接加载本入口。要访问相对路径或运行仓库自带工具，先定位仓库内的本文件；本机仓库根为 `C:/AI_projects/skills_mcp`。

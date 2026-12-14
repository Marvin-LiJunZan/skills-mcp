---
name: paper-table-extract
description: 将论文正文或补充材料中的表格还原为可计算、带单元格出处的原始数据。
---

# 从表格提取数据

**从这里开始**　论文 PDF/Markdown、表号，或作者附带的 Excel/CSV。

1. 优先取作者提供的机读表。对 PDF 用 CCC extract-tables 汇总候选表，按标题和上下文定位原页；Excel 保留工作表名、单元格地址和原始值。把多层表头、单位与脚注保存在字段字典中。

2. 逐行展开试件、材料、指标与工况。均值、标准差、标准误、样本数分列，保留阈值符号、区间和缺失原因。跨页续表继承已核实的表头。

3. 回核每个表的行列数、首末行、极值、负号、小数位与表下注。交付 raw_tables.csv，每条记录含 paper_id、表号、行/列定位、原值、原单位与复核状态。

**交付**　保留原单位、表号和行列位置的原始数据表。

本地现成命令为 `python skills/ccc-paper-converter/ccc_converter_tool.py extract-tables --md-dir 专题目录 --output-file 表格汇总.md --output-csv 候选原表.csv`。保留下游复核所需的原页和表头，不能直接把自动汇总当作规范化训练集。

## 来源与具体取用

- [ccc-paper-converter](../../../skills/ccc-paper-converter/SKILL.md)：实验表聚合与 CSV 导出。
- [zotero_batch.py](../../../tools/mineru/zotero_batch.py)：基于页码和结构回查原表。
- [light-data-engineering](../../../skills/Light-skills/skills/light-data-engineering/SKILL.md)：缺失、单位与来源字段检查。

本机 Codex 使用目录联接加载本入口。要访问相对路径或运行仓库自带工具，先定位仓库内的本文件；本机仓库根为 `C:/AI_projects/skills_mcp`。

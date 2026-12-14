---
name: paper-dataset-assemble
description: 把来自表格、曲线和现有原始文件的数据整理为带工况、样本身份和划分规则的研究数据集。
---

# 构建训练数据集

**从这里开始**　原始数据表、已经标定的点表、试件或组别字典。

1. 先定义一行代表什么，例如一个试件、一次试验或一条曲线上的一个点；分别建立 paper_id、specimen_id、series_id、观测 ID，保留未配对项。

2. 按换算公式统一单位，保留原值；合并材料、加载工况、仪器及处理方法。标记实测、作者汇总、图中估读；舍弃项和待核项列原因。训练就绪表仅取已核实的数据。

3. 检查原表与成表的行数、唯一键、同源重复和目标泄漏。按研究问题预设按论文、试件或时间分组的划分，记录同组样本是否跨集合。交付数据字典、血缘和 train/validation/test 分组清单。

**交付**　带数据字典、出处和独立样本分组的训练集。

## 来源与具体取用

- [light-data-engineering](../../../skills/Light-skills/skills/light-data-engineering/SKILL.md)：数据适用性、拆分与泄漏检查。
- [curve_integration.json](../../../research_intelligence/config/curve_integration.json)：曲线—试件—论文对应及跨材料域约束。
- [ccc-research-workflow](../../../skills/ccc-research-workflow/SKILL.md)：保留原始层和可复算转换记录。

本机 Codex 使用目录联接加载本入口。要访问相对路径或运行仓库自带工具，先定位仓库内的本文件；本机仓库根为 `C:/AI_projects/skills_mcp`。

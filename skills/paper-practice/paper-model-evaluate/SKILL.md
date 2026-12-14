---
name: paper-model-evaluate
description: 从逐样本预测和独立分组复算指标，判断结果能支持哪些主张。
---

# 比较模型与判读结果

**从这里开始**　预测文件、真实标签、分组与预先约定的指标；若只有汇总值则注明。

1. 按预测键对齐所有模型，说明匹配、缺失和失败样本数。复算主要指标，保留方向、单位、分母、分组和估计的不确定性。

2. 在同一测试对象上比较时保留配对；同一论文或试件的相关点按独立组汇总或重采样。对照基线、消融和重要工况，报告反向结果及合理的替代解释。

3. 交付冻结的结果事实表：每行一个对比、指标、样本单位、数值和支持的 run_id。区分验证集和测试集；结果未达预设目标时如实记录。

**交付**　带数值、分母、误差和运行出处的结果事实表。

## 来源与具体取用

- [light-result-analysis](../../../skills/Light-skills/skills/light-result-analysis/SKILL.md)：预设主张、结果卡和不确定性。
- [statistical-analysis](../../../skills/scientific-agent-skills/skills/statistical-analysis/SKILL.md)：检验选择、效应量和置信区间。
- [ts-paper-data](../../../skills/spark-to-paper-skills/skills/ts-paper-data/SKILL.md)：将本研究数值冻结供后续写作使用。

本机 Codex 使用目录联接加载本入口。要访问相对路径或运行仓库自带工具，先定位仓库内的本文件；本机仓库根为 `C:/AI_projects/skills_mcp`。

---
name: paper-model-train
description: 按既定对照方案训练或复现模型，保存可追踪的运行结果。
---

# 执行训练与复现

**从这里开始**　冻结的数据版本、split、模型清单、指标和运行环境。

1. 从最小基线跑通一次 fit→predict→保存，核对输入列和单位。固定数据划分，随机预处理、特征选择和归一化放在训练管线内。

2. 按每个候选的预算运行，保存随机种子、配置、代码版本、软件环境、调参记录和失败记录。保留逐样本真实值与预测值及所属 fold、paper_id 或 specimen_id。

3. 交付 run_id、配置、已训练模型（可适用时）、原始预测、日志和重跑命令。核对批次与 split 对应，同一评估样本的模型间比较能按键对齐。

**交付**　可重跑的训练记录与逐样本预测。

## 来源与具体取用

- [light-experiment-coding](../../../skills/Light-skills/skills/light-experiment-coding/SKILL.md)：种子、运行产物和可复现性契约。
- [scikit-learn](../../../skills/scientific-agent-skills/skills/scikit-learn/SKILL.md)：预处理与估计器组成一条管线。
- [ccc-research-workflow](../../../skills/ccc-research-workflow/SKILL.md)：运行记录与结果表版本关联。

本机 Codex 使用目录联接加载本入口。要访问相对路径或运行仓库自带工具，先定位仓库内的本文件；本机仓库根为 `C:/AI_projects/skills_mcp`。

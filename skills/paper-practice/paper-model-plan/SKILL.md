---
name: paper-model-plan
description: 针对数据、预测对象和泛化场景，确定简单基线、候选模型和公平评估方案。
---

# 选择模型和对照

**从这里开始**　已定义预测目标、样本分组的数据集，及实际时间/算力。

1. 先写明预测对象、部署时能看到的信息及评价单位。按数据量、特征形态和任务设置朴素基线或物理基线，再选能回答研究问题的候选；说明每个模型入选理由。

2. 把同一分组、主指标及方向、计算预算、调参范围和停止条件写入对照表。时序、同试件多点和跨论文章节使用对应分组策略；预处理只从训练样本学习。

3. 锁定验证集选择规则和测试集最终评估时机。训练前就记录什么结果支持假设，什么结果会否定它；保存可交给训练者的实验矩阵。

**交付**　模型选择理由、基线与冻结的实验矩阵。

## 来源与具体取用

- [light-research-plan](../../../skills/Light-skills/skills/light-research-plan/SKILL.md)：对照公平性、主要指标和反证条件。
- [scikit-learn](../../../skills/scientific-agent-skills/skills/scikit-learn/SKILL.md)：按数据形态选择基线与交叉验证。
- [curve_integration.json](../../../research_intelligence/config/curve_integration.json)：按来源或试件评估泛化。

本机 Codex 使用目录联接加载本入口。要访问相对路径或运行仓库自带工具，先定位仓库内的本文件；本机仓库根为 `C:/AI_projects/skills_mcp`。

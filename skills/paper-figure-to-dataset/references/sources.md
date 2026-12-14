# 按功能取用的来源

| 来源 | 在这里的用法 |
|---|---|
| 本地 CivilChart_Extractor/README.md、extract_panel.py | 已标定折线、散点、横纵柱图及分段结果，保留原图哈希与标定。密集曲线交叉需复核身份。 |
| [QuantumBFS · digitize-plots](https://github.com/QuantumBFS/claude-code-skills/blob/main/plugins/digitize-plots/skills/digitize-plots/SKILL.md) | 吸收逐轴标定、按颜色分离和把结果画回原图的做法。本地已实现来源检查与叠图；需要其独立后端时使用上游包自带的 scripts/digitize.py 和该版本的参数说明。 |
| 本地 `research_intelligence/config/curve_integration.json`、`light-data-engineering` | 保留论文→图→试件→数据点的关系；按来源分组评估，分别记录不同材料或试验域。 |

叠图能够检查几何位置，还应另外检查刻度值、正负号、坐标尺度和系列标签。

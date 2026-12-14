---
name: paper-origin-plot
description: 从本研究数值出发，参考 Vivid 的构图，在 Origin 中制作可编辑数据图和投稿图。
---

# 用 Origin 画数据图

**从这里开始**　真实结果表、列含义/单位、目标栏宽和可选 Vivid 参考图卡。

1. 先选比较对象、误差棒含义和合适的图型。用 Vivid 选相似布局，把参考图的构图、配色与本研究数值分别登记。不要从示例图倒推数据。

2. 在本机可用 Origin/OriginPro 上用 originpro 或已配置的自动化接口导入表格。工作簿标记 X/Y、误差和分组，让曲线/柱绑定数据列；按实际版面设栏宽、字号和图例。

3. 保存原生 OPJU、导出矢量或位图和图注。重开工程核查源工作表、图层、数据绑定及误差；按目标宽度查看导出图。缺少 Origin 时可先交付数据与可执行绘图脚本，明确原生工程执行状态。

**交付**　可编辑 OPJU、导出图和源数据对应表。

按 [Origin 的外部 Python 接口](https://www.originlab.com/doc/ExternalPython) 或现有本机 COM 环境，先用一个工作簿和一条曲线验证数据导入、保存与回读。示例只用于核对接口，正式项目从用户数据表生成。

## 来源与具体取用

- [vivid-figure-skill](../../../skills/vivid-illustration-skill/channels/vivid-figure-skill/SKILL.md)：根据真实变量挑选 Vivid 版式。
- [origin-figure-settings.md](../../../skills/ccc-academic-figure-style/references/origin-figure-settings.md)：Origin 原生工程、最终栏宽和导出设置。
- [light-figure](../../../skills/Light-skills/skills/light-figure/SKILL.md)：统计含义和图件验收。

本机 Codex 使用目录联接加载本入口。要访问相对路径或运行仓库自带工具，先定位仓库内的本文件；本机仓库根为 `C:/AI_projects/skills_mcp`。

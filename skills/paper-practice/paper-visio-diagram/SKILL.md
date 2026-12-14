---
name: paper-visio-diagram
description: 将真实方法、模块和数据流组织为可编辑的 Visio 架构图或技术路线图。
---

# 用 Visio 画框架图

**从这里开始**　本研究方法、模块输入输出、代码或流程证据和可选 Vivid 参考图。

1. 先列节点、边和语义，区分数据流、训练反馈与展示注释。每条边能对到实际方法；再按 Vivid 中轴线、层次相近的图选择布局。

2. 用 Visio 原生形状和文本重建模块，连接线粘到对应形状，建立分组；复杂装饰可用矢量资产。可参考 CivilChart 项目的 build_visio.py 中建页、绘图、保存部分，换成本项目节点，写入本项目输出目录。

3. 保存 VSDX 和预览。重新打开、检查文本能编辑，移动一个代表节点检查连线，核对导出后字号、箭头与裁切。若 Visio 不可用，交付节点/边说明和渲染草图并注明状态。

**交付**　可编辑 VSDX、预览和节点—连线清单。

本机原生对象示例在 `C:/AI_projects/_curve_digitization_push_stage/CivilChart_Extractor/paper_aic/revision_20261119/build_visio.py`，该文件自带具体论文及输出路径。复用其建页与绘图方式前需改为新项目参数。其他机器可依据 [Visio Page.DrawRectangle](https://learn.microsoft.com/en-us/office/vba/api/visio.page.drawrectangle) 建立原生形状。

## 来源与具体取用

- [vivid-architecture-diagram-skill](../../../skills/vivid-illustration-skill/channels/vivid-architecture-diagram-skill/SKILL.md)：参考图构图检索与语义适配。
- [scientific-figure-director](../../../skills/scientific-figure-director/SKILL.md)：用论文论点确定框架图内容。
- [ccc-research-workflow](../../../skills/ccc-research-workflow/SKILL.md)：框架图对齐真实方法和版本。

本机 Codex 使用目录联接加载本入口。要访问相对路径或运行仓库自带工具，先定位仓库内的本文件；本机仓库根为 `C:/AI_projects/skills_mcp`。

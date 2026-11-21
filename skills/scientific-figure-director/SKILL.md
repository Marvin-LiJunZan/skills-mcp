---
name: scientific-figure-director
description: Cross-domain scientific figure director. Plan what each manuscript figure must prove, benchmark real published figures, select honest visual encodings, produce editable publication-grade artwork, and audit scientific and visual quality. Use BEFORE ccc-academic-figure-style, plotting, diagrams or image generation when planning or revising scientific manuscripts.
---

# Scientific Figure Director｜科研论文图内容总设计

> **核心约束：先确定科学结论与证据，再确定图类型、分面布局与视觉风格，最后才绘图。禁止“先画漂亮图再编论文故事”。**
> 本技能与 `ccc-academic-figure-style` 互补：**本技能负责“该画什么、依据是什么、逻辑如何组织”**；旧技能可作为某些期刊/图类的绘图样式参考，其具体配色和坐标轴设置不得机械全局套用。

## 0. 强制输入与证据核实

读取：目标投稿期刊及其最新图件规范、论文题目/摘要/核心主张、正文、现有图表、原始数据及处理脚本、真实实验协议、标注样例与实际结果。能访问代码时，检查参数来源和输出。不能访问时明确标记 `UNVERIFIED`，不得假设文件存在或结果已真实计算。

按以下 4 类标记每个候选图：
- `READY`：原始数据/代码/输出可核对且足以绘图。
- `DERIVABLE`：已有数据足够，但需要新增分析脚本/可复现计算。
- `NEEDS_DATA`：需要补充实验、标签、基准或真实数据。
- `UNSUPPORTED`：现有证据无法支持，不得绘出“预期结果”冒充实测。

## 1. Figure-first：先做论文证据地图，再绘图

逐条提取主张（Claim）→ 需要的比较或证据（Evidence）→ 具体数据字段/工况/样本量（Data）→ 方法与代码来源（Provenance）→ 主文图/补充材料（Figure）。

每张图必须填好：
1. **一句话核心结论**（不要写“不同模型性能对比”这类描述性废话）。
2. **读者看完后可检验的科学问题**：是什么、为什么、相较谁、在什么边界条件下成立。
3. **至少一个明确对照/基线/反例**：若是场景示意图则标记“不适用”，但应保证物理或算法结构真实。
4. **证据粒度**：sample/mix/structure/image/experiment/site，包含训练测试划分、重复次数和误差定义。
5. **反驳点**：最可能被审稿人质疑的混淆因素、选择偏差、不确定性、外推、工程约束或算法错误。
6. **图删除测试**：删掉此图后论文失去了哪条关键证据？若没有，合并、移补充或删除。

不要为满足“约15图”而重复同样数据；数量服从科学叙事和投稿期刊规则。对主张不足、数据不存在的图，优先建议开展新实验，而不是用美术“补强”。

## 2. 做视觉文献调研，不只是搜关键词

每个新论文或重要重构任务，检索 5–10 篇真实、相关的近期研究（优先目标期刊和相邻顶刊），另选 2–4 张视觉层级极高但不同学科的图作“构图参考”。对每张记录：
- DOI/完整链接、年份、期刊、Figure 编号、面板 a/b/c 的信息职责；
- 图回答的问题和证据链；创新表达在哪里；
- 几何结构（左右/上下/轴线与真实试件）、信息密度、对比方式；
- 可以**借鉴**的设计原则和不能直接照搬的科学实体、文字、数据、原创美术；
- 目标文章与此图相比缺少哪些真实数据或证据。

**不得臆造参考图、DOI、文献条目。** 不能读取的图片注明“待人工查看”，不可自称已视觉检查。

## 3. 先选图类，再决定编码与版式

| 科学问题 | 优先图类 | 不建议的默认做法 |
|---|---|---|
| 数据源与分布偏移 | 支持重叠/条件密度/分群统计+目标样本覆盖 | 只有 t-SNE 散点证明域相似 |
| 模型精度与泛化 | 成对误差、残差分层、跨域/跨种子/外推矩阵 | 单一 R² 柱状图 |
| 方法结构 | 数据沿真实算法单向流动，突出核心算子、损失和训练/推理差别 | 巨大输入框、多余卡片、无意义箭头 |
| 连续动力学/本构 | 真实实验曲线+预测+分布带、曲线形态/积分/误差 | 只看峰值回归 |
| 材料微观机理 | 真实图像/显微/CT+量化统计+机制假设（注明证据级别） | AI 虚构的显微图当作结果 |
| 三维形态与 FE | 同一相机、比例尺、色标范围、边界载荷、局部放大及误差图 | 装饰性 3D 透视 |
| 拓扑/方案优化 | 真实工程几何→约束→基线与优化方案→同荷载重算→Pareto/可靠性 | 只有最终一张结构透视 |
| 逆向设计 | 性能要求→可行域→候选→前向复核→实验/样本外验证 | 仅展示优化算法流程 |
| 不确定性与可靠性 | 覆盖率-宽度/校准、区间、条件失效点/决策风险 | 没有定义的阴影带 |
| 消融与鲁棒性 | 统一数据划分的相对变化、置信区间、失败案例与敏感性 | 简单堆砌消融柱状图 |

具体参见 `references/figure-pattern-library.md`。

## 4. 多面板“证据递进”，不是图件拼贴

默认每张主图 1 个问题，通常 2–5 个逻辑紧密相关面板；顺序优先：
`(a) 对象/条件→(b) 核心比较→(c) 为什么/在哪成功→(d) 边界/失败`。
方法图则 `(a) 简化输入→(b) 核心算法内部→(c) 约束/训练→(d) 明确输出/验证`。

画前交付低保真 Wireframe（尺寸、主要可视物、panel 关系）供选择，**不要先生成高成本最终渲染**。每个面板必须在图表清单中有唯一职责。减去视觉噪声不能减去关键工程标注。

## 5. 专业制图规则（按图类，不是全局一个配色）

- 数据图：Matplotlib/SciencePlots/PGFPlots 等代码绘制，原始数据、版本、绘图脚本与数字核对；矢量 PDF/SVG，位图仅用于照片/CT/必要渲染。
- 方法机制：优先调用已整合进 [`ccc-academic-figure-style`](file:///C:/JunzanLi_project/skills_mcp/skills/ccc-academic-figure-style/SKILL.md) 第 10 节的架构图管线（参见 [`ccc-framework-architecture-vivid.md`](file:///C:/JunzanLi_project/skills_mcp/skills/ccc-academic-figure-style/references/ccc-framework-architecture-vivid.md) 与 [`vivid-architecture-diagram-skill`](file:///C:/JunzanLi_project/skills_mcp/skills/vivid-illustration-skill/channels/vivid-architecture-diagram-skill/SKILL.md) 196 套 SVG 资产库 + 原生可编辑 PPTX/SVG/PDF 导出，或 Draw.io / TikZ / Python 精确几何矢量），算法模块形状只在表达必要时使用；不能用大矩形假装网络结构。保留 SVG/PPTX/PDF 源图。
- 3D/工程：PyVista/ParaView/Blender/FE 软件真实几何、真实变量渲染；同组相机、视角、色标、坐标尺度一致。Blender 仅用于呈现已计算几何，不能“美术生成”工程结果。
- 颜色语义：类别→离散色；连续单向量→感知均匀顺序色图；相对零点的正负量→发散色图。统一整篇语义，但不同变量不强制蓝=低、红=高。灰度与色觉障碍检查。
- 图中文字以目标期刊的**最终成稿尺寸**审视。Nature 官方建议主文宽 89/183 mm，图中文字 5–7 pt（面板字母另定）；不同 Elsevier 刊物请核验各自要求，不盲套 Nature。按作者偏好，工程曲线四边框、刻度向内，但默认禁止上/右侧刻度，除非投稿要求另有规定。
- 标记颜色、线型、标记形状、误差带、直接标注共同编码；真实量必须有单位、坐标、适用范围、样本量。
- 禁止廉价视觉：圆角卡片阵列、阴影、高饱和荧光、无意义箭头/图标、渐变背板、假立体柱、重复图例、空白大片、文字压图像、不同 panel 不一致的标尺。
- 一切图片生成工具只能用于非数据的概念草图且必须符合目标期刊 AI 图像政策。Nature Research figure guide 明确禁止在研究图中使用生成式 AI，包括生成式修图；图像证据必须用真实数据原图和经过披露的处理流程。

## 6. 导出与评审 Hard Gates

**科学门槛（任一不通过立即退回）**
- 原始数据、绘图输入、单位、处理脚本和论文数字勾稽；
- 无训练测试泄漏、无视觉夸大、无未标记模拟/假设结果、无挑选单个好样本代表总体；
- 误差棒/显著性/置信区间定义正确；同类面板轴域和色标能支持真实比较；
- 机制推断强度与证据匹配，不能把相关性叫作微观因果机理。

**视觉/出版门槛**
- 不看正文也能说出要点；主图有可读图注，Panel a,b,c 逻辑顺序清晰；
- 在 100% 稿件最终尺寸、缩略图与灰度模式均不误导；
- 目标期刊字体/线宽/尺寸/像素要求；位图不伪造分辨率；
- 保留可编辑源、PDF/SVG、PNG 预览、脚本和 manifest；
- 图片与图注一起过人工审核，包括未发现的拼写和模型纹理幻觉。

内容 40、证据可靠性 30、视觉表达 20、出版合规 10，可作为内部 100 分审核维度，**绝不能以高分抵消科学真实性门槛**。

## 7. 标准交付顺序

1. **Figure Audit**：现有图每张留下/合并/重画/删/补实验，以及理由；
2. **Figure Storyboard**：按文章章节列候选 Fig.1–Fig.N，每图一句话结论+证据+状态；
3. **Reference Gallery**：真实论文图参考（期刊、年份、DOI、图号）和可借鉴的构图；
4. **Figure Brief**：每张图的面板草图、尺寸、配色角色、脚本和数据映射；
5. **Rendered Output**：可编辑源 + 发布图 + 导出日志；
6. **Evidence Audit**：一致性核查、缩印截图、失败/异常检验。

使用 `templates/figure-brief.md`；对已存在旧版 figures 先完成 Audit，禁止没有科学内容变更就整套换风格。

## 8. 使用指令范例

“读取当前论文摘要、结果数据、代码与所有现有插图；检索该领域至少 6 篇近年高水平论文的真实插图，建立主张-证据-图表映射，给出保留/删除/需要新增实验的 10 张左右候选图。按目标期刊分栏宽度提供每张图的 a/b/c 构图和参考，确认证据可用后再调用绘图脚本，输出 SVG/PDF 与审图清单。”

## 参考资料

见 `references/figure-references.md`。另见项目根目录 `research/scientific_figure_system_20261022.md`（跨项目图件策划与出版要求）和 `research/scientific_figure_quality_benchmarks_20261022.md`（SciFigAlign、SciFigQual-Bench、SciFigBench 及图文一致性审查），规划整篇论文时先填写 `templates/figure-manifest-template.csv`，每幅图再填写 `templates/figure-brief.md`。本技能中的数值不是所有期刊通用标准，必须以各目标期刊最新官方要求为准。

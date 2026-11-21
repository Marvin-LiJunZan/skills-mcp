# 科研论文插图内容设计与视觉质量工作规程（2026-10-22）
适用：混凝土本构/灌浆/冻融/固废材料/CT重建/基坑拓扑/掌子面与焊缝检测/Scan-to-BIM/skills-mcp。
本文件补充已有 skills/scientific-figure-director/SKILL.md；先运行该技能的 Figure Audit 和 Figure Brief，再按本规程审图。不代替任何期刊的最新作者指南。

## 0 核心思想
不是“代码输出什么就画什么”，也不是“先用AI画好看图片再填内容”。
研究主张 Claim → 可反驳问题 Question → 必要证据 Evidence → 数据与实验单位 Data → 主图角色 → 最合适的视觉编码 → 终稿出版审查。
所有图必须能回答“删掉该图会失去哪条论文证据”；无法回答则删去或合并。
准备阶段优先从目标期刊/相邻顶刊搜 6–10 篇真实论文图；记录 DOI、Fig 编号、各 panel 的证明角色，学习组织方法，不复制图片和未经授权元素。

## 1 四类图件必须分开处理
A 定量数据：Python/Matplotlib/PGFPlots，原数据+脚本+单位核对，导出矢量。
B 方法架构：先明确核心算法算子/训练与推理，Figma/Inkscape/draw.io 编辑矢量，真正的算法结构比输入框占更大面积。
C 工程3D、CT、FE：实际试件/网格/数据驱动的 PyVista/ParaView/Blender 渲染；统一相机、尺度、色标，保留ROI来源、工况信息。
D 图形摘要：遵守目标期刊的AI政策与素材授权；图形摘要不同于科研结果图。

## 2 论文“证据脊柱”：8 个常见角色，不必每篇凑够
01 工程/实验研究对象与难点
02 数据规模、粒度、来源差异、支持覆盖
03 方法核心机制（真正新模块）
04 统一协议下的主要性能对照
05 机理/物理解释（有量化证据）
06 泛化、外推、失败边界、消融
07 工程决策空间、成本、性能、约束
08 独立验证/盲测/重算、可复现审计
每张主图最好围绕一个待检验结论组织 2–5 个面板，顺序一般为(a)对象/条件 (b)核心对照 (c)解释/消融 (d)边界/失败。
统计图避免重复“真值-预测”散点或单一R2条形图；更重视分组残差、样本级误差、外推、置信区间与实用工程决策。

## 3 项目级候选图策划（候选，不代表现有数据足以作图）
### 灌浆材料
Fig-A 源-目标数据支持覆盖：组成特征共同区间+组别密度+目标样本位置；不能仅凭t-SNE证明可迁移。
Fig-B 强度盲测：13个独立配比37条记录按配比聚合、龄期分层残差、预测与参考阈值。
Fig-C 流动度严格mix-level OOF：98配比预测-实测/残差/阈值邻域误差。
Fig-D Transfer有无源数据的学习曲线及多随机种子区间；同划分消融。
Fig-E 工程适用：强度-流动度二维可行域，成本/CO2大小或分组，未测候选用不同标记。
### 冻融混凝土
Fig-A 144条曲线按N=0/100/200/300与C30/C40/C50的真实分布，代表与范围。
Fig-B 四锚点随N变化，含重复/不确定性。
Fig-C 实验 vs 传统本构 vs 预测整曲线，峰前/峰后误差小面板。
Fig-D 能量分解与eta_80随N的变化，明示截断和单位。
Fig-E 条件覆盖率、区间宽度和失败样本；没有相同试件CT配对则不可写成已证实微观机制。
### 基坑拓扑
Fig-A 真实尺寸、荷载、边界、不可设计区、层位的模型。
Fig-B 同相机三维拓扑对照+每层2D平面支撑；杆件粗细/颜色物理含义必须明确。
Fig-C baseline/optimized在相同荷载下重算变形/内力/屈曲，真实数值标注。
Fig-D 多形状、多初始方案与不对称荷载鲁棒性、材料量与约束权衡。
### 掌子面/焊缝视觉
Fig-A 数据来源与域偏移：光照、分辨率、类别、地质差别。
Fig-B 同图像原图/GT/预测/裂隙骨架/叠加，至少含典型和失败案例。
Fig-C 分割+几何双指标：IoU/AP + 连通性、方向和长度差。
Fig-D 跨现场zero-shot/few-shot学习曲线与负迁移，明确标注标注粒度和泄漏审计。
### XCT Hash-SDF
Fig-A 体素→SDF→Hash编码真实实现主流程，核心机制画大。
Fig-B 同物理坐标原CT/重建/误差/局部ROI，比较尺度一致。
Fig-C Dice、boundary-distance、孔隙与连通性误差，不止Dice。
Fig-D 体积、FP16/FP32、查询时间、精度的Pareto，硬件设定相同。
### RAC逆向设计
Fig-A 目标输入→TNN候选→冻结正向代理→独立验证闭环。
Fig-B 一对多配合比逆解集合及性能可行域。
Fig-C 多目标达到率、越界率、成本碳排与失败样本。
### skills-mcp
Fig-A 问题需求→技能结构化描述→候选匹配→方法兼容性→实验验证，不画虚假抽象大脑。
Fig-B 不同任务类型的成功率、负迁移拒绝率、工具选择准确性、实际可执行率。
Fig-C 高价值失败案例和人工复核闭环。

## 4 图面视觉规范（非所有期刊硬标准）
- 数据优先使用白底、少量低饱和类别色；同一实体或方法整篇固定颜色；方法与实验、基线与提出法同时使用实/虚线或marker区分。
- 连续正量：viridis/cividis等顺序色图；正负残差：以0为中心的发散色图；类别：定性色盘。禁止无物理依据的彩虹色热力图。
- 曲线图可保留作者偏好的四边框、向内刻度，不在顶部或右侧加额外刻度；凡期刊规范冲突以期刊为准。
- 空间/三维图必须标尺、方向、量纲、统一相机和色标；不应拿透视装饰代替定量评估。
- Fig a/b/c统一子图高度、对齐和间距；图例不遮挡结果；避免重复坐标轴标签与留白膨胀。
- Nature参考主图宽89/183mm、文本5–7pt；不是CCC/CBM/EAAI通用硬性字体；按投稿终尺寸检验。矢量PDF/SVG保留编辑源。
- 背景装饰图标、厚圆角卡片、渐变面板、投影、拟物插图、3D柱状图不能默认出现。
- 通过全图缩印、灰度、色盲模拟、100%放大、字和曲线裁剪、单位和分组标签一致性等QA。

## 5 出图管理及否决
每张Figure Brief必须包含：Fig编号；一句可反驳的科学结论；主/负对照；原始数据路径；绘图脚本；实验单位；分组拆分；n及不确定性；面板职责；参考图DOI；状态READY/DERIVABLE/NEEDS_DATA/UNSUPPORTED；最终缩印截图。
硬性否决：数据或实验无法追溯、把相关性当机理、训练测试泄漏、不同模型不公平比较、没有定义的置信带、几何图没有真实尺度、虚构CT和微观结构。
制作顺序：审旧图→补证据→新fig表→低保真布局→真实代码出图→排版→自动/人工审图→论文交叉核对。
建议成果文件：figure_manifest.csv、figure_briefs/、scripts/、source/、pdf/、preview_png/、audit.md。

## 6 2026最新政策重点
Elsevier Journal政策：AI可辅助制作概念说明图但须披露；数据图必须真实数据+可复现；原始科研图像不得通过生成式AI伪造或改造；Graphical Abstract不能用通用生成式AI图像工具直接生成。逐刊核对最新要求。
Nature Research Figure Guide较严格，声明研究图不允许生成式AI，包括生成式修图。避免AI绘图直接用于论文科研数据证据。

## 7 核验过的参考
- MIT EECS Figure Design: https://mitcommlab.mit.edu/eecs/commkit/figure-design/
- Nature (2025) scientific visualization checklist: https://www.nature.com/articles/s41556-025-01684-z
- Nature (2026) effective scientific figures: https://www.nature.com/articles/s41562-026-02466-9
- Materials & Design (2019) visualization heuristics: https://www.sciencedirect.com/science/article/pii/S0264127519303065
- Royal Statistical Society chart choice: https://royal-statistical-society.github.io/datavisguide/docs/choosing.html
- Nature Figure Guide: https://research-figure-guide.nature.com/figures/preparing-figures-our-specifications/
- Elsevier journal AI policy: https://www.elsevier.com/en-au/about/policies-and-standards/generative-ai-policies-for-journals
- Elsevier artwork: https://www.elsevier.com/about/policies-and-standards/author/artwork-and-media-instructions
- Crameri (2020) misuse of colour: https://www.nature.com/articles/s41467-020-19160-7
- Matplotlib official colormap selection: https://matplotlib.org/stable/users/explain/colors/colormaps.html
- PLOS ten simple rules: https://journals.plos.org/ploscompbiol/article?id=10.1371/journal.pcbi.1003833
- 3D PyVista vector export: https://docs.pyvista.org/api/plotting/_autosummary/pyvista.plotter.save_graphic
- Nature Communications inverse design figure example: https://www.nature.com/articles/s41467-023-40854-1
- Nature Machine Intelligence optimized structure-response figure: https://www.nature.com/articles/s42256-025-01067-x

本文件是检索总结和候选策划，不是已生成、已验证各项目真实实验图。
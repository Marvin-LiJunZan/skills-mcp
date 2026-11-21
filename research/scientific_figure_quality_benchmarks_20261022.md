# 2026 科研图片“内容-图注-正文”联合审查：最新可复核研究（2026-10-22）
这是 research/scientific_figure_system_20261022.md 的补充资料；以下是已公开论文/预印本和代码入口，未声称已在本地运行模型。

## 为什么审图不能只看美观？
同一张图可能字体清晰、布局漂亮，但完全不能支撑正文的科研主张。需独立核验：数据真伪与统计协议、图与图注匹配、图与正文研究主张匹配、视觉可读性及误导风险。
设计出图算法须先计划证据，后做视觉优化；审图AI只能给建议，不能代替人审或检验实验。

## 最新三项关键研究
1. SciFigAlign (arXiv 2607.27066, 2026-07-29)：3,857 幅图；四维 Clarity、Relevance、Informativeness、Structure；依赖图、图注、引用段落及文章上下文。论文报告测试集n=396上的宏平均MAE 0.3524、文内成对排序81.64%。代码 https://github.com/FrankDengAI/SciFigAlign ；论文 https://arxiv.org/abs/2607.27066 ；数据 https://huggingface.co/datasets/haihanlamu/SciFigAlign 。这属于预印本研究，不等于评分可自动判定科研真伪。
2. SciFigQual-Bench (arXiv 2607.27084, 2026-07-29)：6,308幅图，人评五维：视觉清晰VC、结构布局SL、图注一致CC、正文一致CTX、误导风险MR；公开eval1200。论文 https://arxiv.org/abs/2607.27084 ；数据 https://huggingface.co/datasets/haihanlamu/SciFigQual-Bench ；代码 https://github.com/FrankDengAI/SciFigQual-Bench 。审稿时没有caption或正文，不能凭空给对应维度的准确分。
3. SciFigBench (arXiv 2610.27087, 2026-10-19)：4,352幅方法图、40,670条QA，用来测试密集内容识别、模块关系和信息流追踪；代码 https://github.com/LeNcyer/SciFigBench ；论文 https://arxiv.org/abs/2610.27087 。用于检查算法架构图中真正的箭头/依赖是否可理解，比“好看不好看”更接近技术需求。
对照：PLOS ONE 2025 MEDVIS关注留白、色彩、复杂度和视觉数量，作者也指出只有外观评分存在局限：https://journals.plos.org/plosone/article?id=10.1371/journal.pone.0336917

## 建议加入skills-mcp的FigureQA四级门
G0 真实性：原始文件→脚本→可复算图（不可仅靠多模态模型打分）；缺失则UNVERIFIED，禁止通过。
G1 语义：图像/Panel标签/Caption/引用正文一致，人工校验定量结论，不把颜色叫因果。
G2 视觉：最终期刊宽度、轴刻度、单位、文本、灰度/色觉友好、图例遮挡、可读面积、Panel对齐。
G3 比较与有效性：基线公平、统计单位和分组、误差定义、反例/失败与外推边界。
优先用规则检测文件尺寸/色标/标注，再用SciFigAlign/SciFigQual进行“建议排序”，最后人审；评分高不代表数据真实。

## 对我们的科研项目的用法
- 已发表高质量图作为设计案例库；记录原论文、DOI、Figure编号、面板责任。
- 在论文目录建立figure_manifest（图、caption、引用段落、数据脚本、结论一句话）。
- 同一张图原版→重构版用双盲人工比较，比较科学信息、推理难度、版面效率、真实性（避免只比主观“漂亮”）。
- 方法架构图额外使用SciFigBench式QA：输入/核心算子/训练-推理箭头/约束/输出，能否正确追踪？不能则重画。
- 图内容缺失：先要求增加实验或分析，绝不靠生成式图像补造。
- 上述模型代码/数据是否可在当前5070 Ti环境成功运行，应单独检验，不得声称已部署。

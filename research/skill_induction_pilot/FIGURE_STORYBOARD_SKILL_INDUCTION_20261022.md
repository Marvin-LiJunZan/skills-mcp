# skills-mcp论文图件Storyboard：Evidence-Audited Skill Induction
日期2026-10-22；基于PAPER_DRAFT_ZH.md、DATASET_DESIGN_V1.md、BENCHMARK_SPEC.md、outputs、现有make_figures.py和3张SVG。
**论文主题不可漂移为“普通RAG找学科算法”**；当前主线是：从科研交互的真实纠错提取→可执行、可溯源的技能→跨项目任务独立验收。后续“跨领域方法推荐”可单独成篇。

## 当前核实的数据边界
- 扫描581份源文件，仅260份有当前解析器识别的角色头，321份未按当前规则解析；可读8097角色段落、去重用户段落1992（依当前解析定义）。
- 266条弱纠错候选（显式143/疑似123），并非人工确认正例；64条**待人工标注**队列，不是已标注训练集。
- 项目分区196/21/49是候选事件的启发式隔离，不是性能统计；另有6道合成smoke任务、34项工程单测，不等于模型评测。
- 现有fig_a_corpus_coverage.svg、fig_b_weak_candidates.svg、fig_c_proposed_method.svg均属预研究阶段；不要生成“成功率提高xx%”的假图。

## 主文图件：8–10张（目前只有Fig.1/2/4的部分可做）
| Fig | 必须证明的主张 | 具体面板与视觉内容 | 数据/脚本 | 状态 |
|---|---|---|---|---|
| 1 科研纠错为何不同于摘要 | 长对话中的纠错包含可验证条件，单纯复述会丢失证据与验收契约 | (a)去敏的典型对话片段与失败文件；(b)红色指向的纠错条件/证据；(c)同一事件转换为trigger→test→artifact对照；按上下排列，右侧为最终可复用契约 | 人工批准脱敏案例、真实哈希与原文件索引 | DERIVABLE，脱敏审查后 |
| 2 语料覆盖与偏差 | 提取器只能覆盖部分日志，漏解析不能被隐瞒 | (a)581→260可解析/321未解析的流量；(b)候选266的类别构成+置信状态；(c)项目×格式可解析性矩阵，标样本量及缺失比例 | outputs/audit.json、private_all_candidates.csv | READY重画；不得用“260/581”表示真实数据总体召回 |
| 3 纠错标注与一致性 | 哪些文本是真纠错？如何辨别新增需求、抱怨和已修复？ | (a)互斥分类体系树（非所有“改一下”都是错误）；(b)双标注员混淆矩阵 + κ/α及CI；(c)证据充足/不足典型对比 | ANNOTATION_GUIDE.md；64队列+随机负例双标注 | NEEDS_DATA（人工标注尚未完成） |
| 4 证据审计式技能归纳机制 | 创新是**从源证据到可执行规则**，而不是华丽agent连线 | 横向核心占大部分：源片段+工具日志→事件链接→Typed Skill（preconditions/trigger/steps/forbidden/checks）→独立验收；下方极细Provenance边和reject/unverified处理 | pilot.py、quality_gates.py、输出skill_proposals.json | DERIVABLE：现有fig_c_proposed_method.svg作重构底稿 |
| 5 评测独立性与可执行验收 | 评测任务与历史对话隔离，工具预算公平、标准由隐藏测试判断 | (a)项目组隔离train/val/test；(b)一个**新任务**沙箱与gold hidden tests；(c)B0 noSkill/B1 RAG/B2 directSkill/B3 noProvenance/B4 full方法对照；(d)相同预算锁定条件 | BENCHMARK_SPEC.md、task_manifest + harness | DERIVABLE方案；实际基准数量NEEDS_DATA |
| 6 真实任务成功率 | 完整方法能提高独立可执行任务通过率，而不只是生成更多技能 | (a)五基线配对pass@1比例及95% project-block bootstrap CI；(b)逐任务success flip 0→1和1→0；(c)不同任务家族成功率热图+实际n | agent execution runs; 30–50 task pilot, 后续120–180任务 | NEEDS_DATA；不得把6道smoke计入主结果 |
| 7 模块因果贡献 | 纠错、证据追溯、验收器哪个带来收益/代价？ | (a)五设置的paired Δ成功率森林图；(b)错误证据引用/未证实完成率/越权行为分组；(c)任务复杂度下增益变化 | 相同任务/模型/工具预算下消融输出 | NEEDS_DATA |
| 8 跨项目迁移与负迁移 | 技能可跨项目复用，但有明确适用边界 | (a)train领域→heldout领域的转移收益矩阵；(b)skill可触发条件命中/误触发率；(c)2个成功与2个失败的结构化异领域任务 | 冻结留出项目、禁止相似测试泄漏、技能索引与执行日志 | NEEDS_DATA |
| 9 科研图/数值的现实修复案例 | 真实可执行修复具有可复核的artifact链 | 横向两个行案例：(a)分组划分泄漏→修复→隐藏测试；(b)图表数值与文稿不一致→脚本更新→匹配；每行原状态/操作/证据/评分 | 来自独立评测任务的真实执行轨迹（不能摘测试gold作展示）；授权脱敏 | NEEDS_DATA |
| 10 可靠性与计算成本 | 成功率改善不能以过度时间/工具调用或安全约束违规为代价 | (a)实际tokens/成本 vs verified-pass Pareto；(b)证据支持率与约束违规率散点/条形；(c)典型负迁移错误分类 | 工具日志、定价/计时口径、验证器记录 | NEEDS_DATA，若无足够结果放附录 |

## 图像设计指导与布局草图
- Fig.1 (左35%)错误场景截图/经过授权的抽象化文本片段 | (中30%)用户指出缺陷、可核验产物 | (右35%)技能契约。别用大型机器人头像。
- Fig.4 核心Typed Skill“真实结构”要占≥45%画幅。仅关键节点有矩形框；用小字标注 provenance hash/test，不要蓝粉绿大卡片。
- Fig.6/7/8 统一横轴成功差百分比点或pass比例；置信区间应按**项目/任务配对**统计，而非把重复seed当独立样本；对未通过任务保留失败原因。
- Fig.2 角色解析成功率只称**解析覆盖率**，不冒充标注召回率。未解析的321必须被画出来。
- 用户历史会话中私有文件名、路径、工程名称、私人话语不得原样公开；展示经过授权的人工作品级例子，保持证据链哈希内部可重现。

## 现在应当动手的图
1. 保留并重构现有 `fig_a_corpus_coverage.svg` 为Fig.2，将可解析/不可解析作主视觉。
2. `fig_b_weak_candidates.svg` 不直接作为真实纠错类型图；等人审标注后才能作为Fig.3。
3. `fig_c_proposed_method.svg` 重新以“Typed Skill + executable acceptance contract”为中心，而不是普通5框工作流。
4. 主结果Fig.6–10必须等独立执行协议后作图。最重要的不是美化，而是把bench真正跑通。

## 图删除测试
- Fig.2删除→失去数据来源可信度审查；Fig.4删除→看不见方法与普通摘要/检索的根本差别；
- Fig.5删除→难以证明无训练/测试污染；Fig.6删除→论文没有主要实证性能；Fig.7删除→不能归因创新组件；Fig.8删除→跨项目泛化只剩口号。
- 未获得结果前这是**规划稿**，不可发表实证结论。独立任务数/统计效能由实际评测确定。

## 参考与竞争基准
- SkillGenBench (2026): https://arxiv.org/abs/2605.18693
- SkillLearnBench (2026): https://arxiv.org/abs/2604.20087
- SkillsBench (2026): https://arxiv.org/abs/2602.12670
- Microsoft SkillDisCo (2026): https://www.microsoft.com/en-us/research/publication/skill-disco-distilling-and-compiling-agent-traces-into-reusable-procedural-skills/
- ScienceAgentBench: https://github.com/OSU-NLP-Group/ScienceAgentBench

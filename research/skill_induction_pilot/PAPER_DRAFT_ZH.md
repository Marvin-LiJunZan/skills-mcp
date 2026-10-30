# 论文中文工作稿（非投稿终稿）

English title: Evidence-Audited Skill Induction from Long-Horizon Scientific Agent Interactions
Chinese title: 面向长期科研智能体交互的证据审计式技能生成方法

## Highlights (预期贡献，尚待实验验证)
- A provenance-preserving scientific interaction corpus and correction annotation protocol.
- A typed correction-to-skill framework with executable, auditable acceptance contracts.
- A cross-project agent evaluation designed to test transfer and prevent benchmark leakage.

## Abstract（研究计划版本，不能冒充完成实验）
长期科研任务中的智能体常反复遭遇相似的错误，包括实验数据划分泄漏、未执行的脚本被报告为已完成，以及论文图表与计算结果不一致。现有基于长对话摘要的经验复用方式容易丢失用户纠错的触发条件、实际修复证据与可执行验收标准。本文拟研究一种证据审计式技能生成框架，通过识别人机交互中的纠错事件，将其结构化为包含触发条件、操作步骤、风险约束、来源证据和自动验收规则的可调用技能，并通过跨项目的独立科研编程任务评价技能的迁移效果。现阶段已完成对原项目581份可读对话/历史文件的离线扫描、基于角色邻接与启发式词表的候选抽取、按项目分组的训练/验证/测试隔离及证据引用检查。初步获得266条待人工复核的纠错候选事件，建立64条人工标注队列；由于321份文件无法按当前角色头规则解析，这些数量不能代表完整交互语料，也不能用于推断自动提取精度。端到端技能生成、实际任务成功率和对照实验仍处于待实现阶段。本研究将在获得独立标注与可执行验证结果后，评估纠错信息和证据追溯是否能提高科研智能体的任务可靠性。

注：这段是研究计划与真实可复现实验进度摘要，而不是投稿结果摘要。完成真实实验后应替换标有待测的内容。

## 1. Introduction
土木及材料科学中的计算研究跨越文献整理、数据清洗、数值建模、仿真、结果绘图和论文交付。智能体在不同科研项目中重复执行这类工作，但历史对话往往以不连续的自然语言形式散落在项目日志中。用户对智能体的纠错不仅指出回答内容的问题，还包含研究规范、质量约束与验收标准。不过，单纯总结历史对话会混淆用户愿望、助手自述和经实验确认的事实，难以直接用于新任务的可靠执行。

因此，我们将研究问题限定为：从不完整长期科研协作记录中抽取可审核的纠错事件，如何将其转化为可执行的、能够回溯到原始证据的领域技能？本文明确区分对话解析、纠错提取、技能构造和下游执行评估。前两者的候选数量不是技能效果指标，真正的有效性需由在保留项目上的独立执行任务判断。

现有 Skills/MCP 开源组件可以作为工程基础，但不能作为本方法的原创算法。论文将突出源证据与执行契约之间的结构化连接，并通过去掉纠错、证据以及验证器的消融检验各模块作用。

## 2. Dataset and Problem Definition
数据来源为 Skills-MCP 仓库中恢复的项目历史对话。恢复文件不等同于完整会话，且角色标签和部分工具步骤缺失。初步扫描581份文件中，260份可识别至少一段当前支持的角色头，其余321份无法恢复角色序列。按当前解析定义可读取8097个角色段落；去重后识别到1992个不同用户段落。本文暂不采用上述数字推断真实交互规模。

定义一个候选纠错事件 e=(p,f,t_a,t_u,h,y)，其中p为项目标识，f为源文件，t_a和t_u为紧邻的助手与用户段落索引，h为可核查源内容哈希，y为候选类别。经独立人工审核的正例才能进入正式纠错训练集。对无法验证是否修复的事件进行未解决标记，而不能直接把助手“已修复”文本当成成功证据。

## 3. Proposed Method
3.1 Interaction normalization and source preservation.
3.2 Correction event detection and chain linking.
3.3 Evidence-grounded typed skill induction.
3.4 Executable quality gates and provenance verification.
3.5 Skill selection and cross-project generalization.

当前已实现内容仅涵盖3.1的保守角色解析、3.2的弱候选挖掘，以及3.3的带来源索引模板草案。正式的LLM技能生成与执行环节仍待开发和验证。

## 4. Experimental Setup
项目隔离的train/validation/test；B0无Skill、B1历史检索RAG、B2直接Skill生成、B3有纠错无证据审计、B4完整方法。所有配置在真实试验前冻结，使用相同工具权限及预算。主指标为独立验收脚本的成功率，次指标包含证据支持率、约束违反率、失败类别和执行成本。

## 5. Results and Discussion（现阶段只包含数据与工程预检）
当前代码处理了581份索引文件，规则产生266条弱纠错候选（显式143、疑似123），跨项目分区为196/21/49条。生成5份需要人工审核的技能模板草案。引用的训练候选证据检查未发现断链；34项工程单元测试全部通过；另构造6道合成示范题，但尚未使用真实智能体执行。这些数字仅证明数据链路和程序不变量可运行，不证明模型表现改善。

待测：人工标注精确率与一致性、下游agent成功率、源证据忠实度、跨项目迁移、主要消融及失败分析。

## 6. Conclusions
待实际智能体对照实验与显著性分析完成后填写。现阶段不能宣称该框架在性能或泛化方面优于现有方法。

## Planned figures and tables
Fig. 1 Research problem and evidence-audited workflow (method schematic)
Fig. 2 Dataset sources, recovery quality and availability (audit)
Fig. 3 Correction event taxonomy and annotation protocol (dataset)
Fig. 4 Structured skill schema with grounding chain (method)
Fig. 5 Benchmark task setup and isolated evaluation (experiment)
Fig. 6 Task success with 95% uncertainty across baselines (PENDING)
Fig. 7 Constraint violations and provenance support (PENDING)
Fig. 8 Ablation: correction/evidence/verifier modules (PENDING)
Fig. 9 Cross-project and cross-model transfer (PENDING)
Fig. 10 Representative verified failure-to-repair cases (PENDING)
Table 1 Corpus characteristics and limitations
Table 2 Existing methods vs proposed capability boundary
Table 3 Human annotation agreement and class distribution (PENDING)
Table 4 Main paired comparison (PENDING)
Table 5 Cost / latency / robustness (PENDING)

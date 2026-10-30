# Skills-MCP 初步语料审计与技能候选（非论文实验结果）

生成时间（UTC）：2026-10-21T12:54:31Z

## 实际本地扫描
- 索引文件：581；可读：581；缺失：0
- 可识别角色段落：8097；用户段落：2229
- 规范化去重后的不同用户段落：1992
- 去重移除的用户重复段落：237
- 具有紧邻助手消息且被规则命中的纠错**候选**：266
- 候选类别：{"figure_manuscript": 49, "other": 93, "execution_verification": 71, "evidence_provenance": 19, "delivery_completeness": 15, "scientific_validity": 15, "data_integrity": 4}
- 候选集分区：{"train": 196, "test": 49, "validation": 21}
- 可供人工审核的抽样：64
- 模板化 Skill 草案：5；训练集证据引用有效：True
- 真实端到端任务成功率：**尚未测量**
- 人工标注纠错精确率：**尚未测量**

## 必要说明
这是一轮无模型调用、启发式抽取的离线工程预检，不是 LLM 蒸馏实验。候选来源可追溯，但尚未证实“用户反馈=真实纠错”或“助手回复=已验证修复”。生成的技能是手工定义模板+真实候选证据链接，并非模型学习所得，更不能作为论文方法的有效性证明。

## 下一轮科研实验
1. 双人独立标注部分候选，给出 Cohen kappa 或 Krippendorff alpha。
2. 强制跨项目 train/validation/test，测试集不得进入检索库/Skill 生成。
3. 构造有确定性验收的科学编程新任务，评价 no skill / RAG / direct-skill / correction-aware / evidence-audited。
4. 收集执行日志、成本和验收测试，统一参数预算，至少三次随机种子重复。
5. 仅报告实际运行成功率、约束违反率、证据支持率，不用关键词命中替代科研模型得分。

## 检测局限
- Markdown headings can miss nested/raw exported message markers.
- Keyword-selected events are NOT manually confirmed corrections.
- A reported fix is not necessarily executed or verified.
- Text snippets may contain sensitive project data; keep outputs local.
- Chronology cannot be established reliably for all source files.
- Deduplication is exact after whitespace normalisation, not semantic.
- Identical user segments across project partitions are quarantined from candidate outputs.

# 按功能取用的来源

| 来源 | 吸收与衔接 |
|---|---|
| 本地 `skills/ccc-literature-scout/ccc_literature_tool.py`、`skills/scholar-studio-workspace/SKILL.md`、`cnki-search` | 复用 WoS、开放元数据、中文检索和已有 BibTeX/CSV 矩阵；外文题名翻译另存。按 ISSN/刊名、目录版本记录分区。Scholar Studio 的 only-top 开关包含 Top/Q1/一区逻辑，严格的二区口径须另筛。 |
| 本地 `paper-rag`、`light-literature-search` | 查原文段落并定位研究对象、方法、指标和验证场景。 |
| [academic_writer 的 bibliometric_analysis](https://github.com/nqmn/academic_writer/blob/main/methodology/bibliometric_analysis.md) | 借鉴检索范围、纳入记录、数据清洗和按问题选分析方法；对检索领域做出的判断写明分母。 |
| [bibliometrix](https://github.com/massimoaria/bibliometrix) | 可选 R 工具。共词使用关键词字段，共被引/耦合需要引用字段。保存数据库原始导出、关键词同义表和计算参数。使用原导出保留这些字段；本 skill 的两列统计表仅供计数。 |

对“哪些方法在真实重叠曲线上验证过”的问题，先在各篇实验段找真实图来源、重叠条件、评估单位和指标。正文仅说多曲线、没说明重叠时留作未判定。缺失覆盖与有证据的反例分别记录。

---
name: universal-patent-skill
description: >-
  全栈通用专利与知识产权工程技能总成（7 合 1）：融合 CNIPA 中国发明/实用新型/外观专利交底书与五书撰写、学术论文转专利、代码项目证据包交底、专利点挖掘与 1+N 围栏布局、多库查新与对抗式证据链审计、专利解读与 Claim Chart 对照表、专利蒸馏（文风/权要思路）、审查意见（OA）答复、发明分案规划、海外专利（USPTO / EPO / PCT）合规审查，以及“专利 + 软著 + 论文”三位一体时间窗口与 CPCC R11 软著协同保护。当用户提出任何专利挖掘、查新、撰写、审稿、改稿、附图合规化、OA 答复、对照表、分案、海外专利或软著协同需求时优先触发。
version: "1.0.0"
user-invocable: true
argument-hint: "[交底书 / 申请文件五书 / 论文转专利 / 专利审稿改稿 / 查新检索 / 对抗审计 / 读专利 / 对照表 / OA答复 / 分案布局 / 专利蒸馏 / 海外USPTO-EPO-PCT / 软著协同]"
---

# 通用专利与知识产权全栈技能（Universal Patent Skill）

本技能整合了 **4 个 GitHub 顶级开源专利技能仓库**（存放于 `upstream/`）与 **3 个本地专业专利/知产技能**（位于 `../` 兄弟目录），提供从**专利挖掘 → 查新审计 → 交底书/五书撰写 → 附图合规化 → OA 答复 → 海外布局 → 软著协同**的一站式路由与质量门禁。

> **免责声明与不可逾越红线**：本技能产出均为面向发明人、专利代理师或律师审阅的**工程底稿与审计参考**，不构成法律意见，不代替官方递交，不承诺新颖性、创造性、授权前景或 FTO 结论。

---

## 一、智能路由判定表（按用户意图加载对应模块）

先根据用户需求命中下表，再 **`Read`** 对应核心规范与上游子技能，**不要一次性加载所有上游文档**。

| 场景类别 | 典型触发词 | 首选精炼规范（必读） | 深度子技能 / 上游工具入口（按需加载） |
| :--- | :--- | :--- | :--- |
| **1. 专利审稿、体检与改稿** | 看看专利有啥要改的、审稿、修权利要求、修说明书、附图合规化、降维防绕过 | `references/01-cnipa-compliance-and-redlines.md`<br>`references/03-drafting-and-claim-ladder.md` | `upstream/cyy1018abc-kyy_patent-research-skill/drafting/SKILL.md` |
| **2. 学术论文 / 实验转中国发明五书** | 论文转专利、P001 溯源、权利要求书+说明书+摘要+附图、LaTeX/Word 申请文本 | `references/01-cnipa-compliance-and-redlines.md`<br>`references/03-drafting-and-claim-ladder.md` | `../nature-skills-upstream/skills/nature-paper-to-patent/SKILL.md` |
| **3. 代码 / 工程项目专利挖掘与证据交底** | 从代码挖专利、专利点挖掘、证据包、SHA-256 绑定、Claim Ladder、代理所交底 | `references/03-drafting-and-claim-ladder.md` | `../Light-skills/skills/light-patent-disclosure/SKILL.md`<br>`upstream/handsomestWei_patent-disclosure-skill/skills/patent-disclosure/SKILL.md` |
| **4. 企业标准八节表格交底书（Word 交付）** | 企业交底书模板、八节表格、Mermaid 转高清 PNG 嵌 Word、无 LaTeX 乱符 | `references/03-drafting-and-claim-ladder.md` | `upstream/ichen-dev_patent-writing-skill/SKILL.md` |
| **5. 交底转申请文件 / 案卷一条龙 / 发明分案** | 申请文件四件套、交底申请一起做、发明分案、母案与分案、专利围栏 1+N | `references/01-cnipa-compliance-and-redlines.md`<br>`references/03-drafting-and-claim-ladder.md` | `upstream/handsomestWei_patent-disclosure-skill/SKILL.md`（路由至 `patent-application` / `patent-docket`） |
| **6. 查新检索与现有技术对比** | 专利查新、现有技术检索、著录查询、海外专利检索、IPC/CPC 检索式 | `references/02-research-and-audit-protocol.md` | `upstream/cyy1018abc-kyy_patent-research-skill/research/SKILL.md`<br>`upstream/handsomestWei_patent-disclosure-skill/skills/patent-search/SKILL.md` |
| **7. 对抗式证据链审计（需显式授权全量）** | 全面审计、audit、覆盖率台账、对抗验证、证伪、检索盲区、引文核查 | `references/02-research-and-audit-protocol.md` | `upstream/cyy1018abc-kyy_patent-research-skill/audit/SKILL.md` |
| **8. 读专利 / 专利地图 / 专利蒸馏** | 读懂这篇专利、公开号解读、专利地图、蒸馏文风、学权要思路 | 按需直入上游 | `upstream/handsomestWei_patent-disclosure-skill/skills/patent-reader/SKILL.md`<br>`.../patent-map/SKILL.md` / `.../patent-distill/SKILL.md` |
| **9. 审查意见（OA）答复与政策口径** | OA 答复、审查意见、创造性答辩、国知局审查口径、政策简报 | `references/01-cnipa-compliance-and-redlines.md`<br>`references/03-drafting-and-claim-ladder.md` | `upstream/handsomestWei_patent-disclosure-skill/skills/patent-oa/SKILL.md`<br>`upstream/cyy1018abc-kyy_patent-research-skill/drafting/SKILL.md` |
| **10. 权利要求对照表（Claim Chart）** | 对照表、claim chart、无效对照、FTO 初筛、特征逐格比对（需用户点名） | `references/02-research-and-audit-protocol.md` | `upstream/handsomestWei_patent-disclosure-skill/skills/patent-chart/SKILL.md` |
| **11. 海外专利（USPTO / EPO / PCT）** | 美国专利、USPTO、MPEP、35 USC 112、欧洲专利、EPO、EPC、PCT 国际申请 | `references/04-overseas-uspto-epo-pct.md` | `upstream/RobThePCGuy_Claude-Patent-Creator/skills/`（按子模块读取） |
| **12. 实用新型边界 & CPCC R11 软著协同** | 实用新型、纯硬件构造、软件著作权、R11 网申、60 页源码、论文/专利时间窗口 | `references/01-cnipa-compliance-and-redlines.md` | `../patent-disclosure-skill/SKILL.md` |

---

## 二、全局强制铁律（跨所有场景生效）

1. **事实与证据铁律（防幻觉）**
   - 严禁编造专利公开号、实验指标、代码逻辑或对比文件引文；缺失事实标记 `UNKNOWN` / `[待确认]` 并写入开放问题清单。
   - 数值参数必须溯源分档：**A 级（实测/代码/论文实证）**、**B 级（公开文献/标准）**、**C 级（实施例示例范围，必须显式声明不得伪装实测）**。
2. **CNIPA 形式与实质双红线**
   - **法 25 条客体红线**：软件/算法发明必须“技术问题 + 具体技术手段 + 量化技术效果”三要素合一，规避“智力活动规则和方法”；**实用新型**绝对禁止出现软件、算法、代码或纯方法流程。
   - **独权梯度原则**：独权适度上位防规避（Design Around），把具体滤波核、固定超参、具体模型名下沉到从权；**严禁把离线训练/标定步骤写成在线推理步骤**。
   - **附图硬规**：CNIPA 附图必须为**纯黑白线条图**（不得交彩色图、彩色热力图或彩色截图；原则上不用照片代替附图）；附图页底部**只能写“图 X”，严禁附带文字图题**；标号与说明书文字严丝合缝。
   - **时间窗口铁律**：**发明专利申请日必须严格早于对应论文/预印本（arXiv）/开源发布/答辩的公开日**，否则自毁新颖性。
3. **保密与脱敏红线**
   - 公开样张、附图和实施例中，如涉及甲方工程标段全称、未公开项目编号、内部人员姓名/联系方式，须提醒或执行脱敏。
4. **交付前必做核对**
   - 编译或导出（PDF / DOCX）后必须核对：**源稿与成稿时间戳一致**、**无损坏/残缺插图**、**Word 表格正文无未渲染 LaTeX 源码**、**摘要 ≤ 300 字**、**所有“所述”均有先行引用基础**。

---

## 三、目录结构与上游维护

- `references/`：融合 7 大来源提炼的 4 份核心操作手册（日常任务读这 4 份即可覆盖 80% 需求）。
- `upstream/`：4 个 GitHub 上游仓库完整镜像（保留其原始模板、校验脚本、子技能 `SKILL.md` 与 `prompts/`）。
- `scripts/update_upstreams.ps1`：一键 `git pull` 同步全部 4 个 GitHub 上游仓库。
- 本地兄弟技能直连：
  - `../patent-disclosure-skill/`（CNIPA 指南 + CPCC R11 软著工具）
  - `../Light-skills/skills/light-patent-disclosure/`（证据包 + `disclosure_gate.py`）
  - `../nature-skills-upstream/skills/nature-paper-to-patent/`（论文转五书 + `validate_patent_draft.py`）

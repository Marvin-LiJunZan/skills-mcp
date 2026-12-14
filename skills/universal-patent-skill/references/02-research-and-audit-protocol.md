# 02 · 先行技术检索、覆盖率台账与对抗式证据链审计

> 融合 `cyy1018abc-kyy/patent-research-skill`（research + audit）、`handsomestWei/patent-disclosure-skill`（patent-search + patent-chart）与 `ichen-dev/patent-writing-skill`（多库查重门禁）。

---

## 一、先查新后撰写原则

1. **禁止无检索动笔**：正式定稿交底书或申请文件前，须先完成现有技术检索并记录真实检索日期（当天 `YYYY-MM-DD`，严禁抄写示例日期）。
2. **严禁编造文献**：所有写入背景技术或对比分析的专利号/论文均须来自真实检索或用户提供的账本；检不到有效结果时如实记录检索式、平台与空结果，不得虚构。
3. **多源覆盖建议**：
   - 国内专利：CNIPA 公布公告查询、Patentscope、国家知识产权公共服务网、智慧芽/佰腾/SooPAT 等；
   - 海外专利（用户点名海外时）：Google Patents、USPTO、Espacenet（EPO）、J-PlatPat；
   - 非专利文献（NPL）：Google Scholar、CNKI、IEEE Xplore、arXiv、GitHub。

---

## 二、对抗式证据链审计六阶段（Full Audit 模式）

> **模式门禁**：默认 `guidance` 模式仅做单点核查与方法说明；仅当用户**显式授权**“全面审计 / 出审计报告”时，才启动完整六阶段审计并落盘台账。

| 阶段 | 核心任务 | 产出与硬约束 |
| :--- | :--- | :--- |
| **A1 概览与台账** | 将独权/核心方案拆分为原子技术特征，按 `要素 × 数据源 × 分类号(IPC/CPC)` 建立覆盖率台账 | `claims-map.md` + `audit-ledger.json` |
| **A2 覆盖率狩猎** | 逐单元核查检索记录，由“覆盖批评家”识别未检数据源、同义词漏检与分类号盲区 | 更新台账单元状态与 `checks` |
| **A3 对抗验证** | 切换为**专职证伪（Verifier）**视角：先假设候选“要素↔对比文件”映射错误，寻找反证、上下文偏差或条件差异 | 避免确认偏误与自评虚高 |
| **A4 三态结论契约** | 输出结构化三态结论：`confirmed` / `needs_validation` / `rejected` | 仅 `confirmed` 可赋予 `X/Y/A` 影响类目，且**必须附逐字原文 + 段落定位**；做不到自动降级 |
| **A5 独立复核** | 逐条核对引文是否逐字可溯、定位是否漂移 | 工具未运行时，结论开头必须标明 `⚠️ 未经验证工具校验` |
| **A6 中立报告** | 派生中立审计报告与待验事实清单 | 只给修改建议与缺口，不重写被审计工作区、不承诺授权 |

---

## 三、权利要求对照表（Claim Chart，须用户显式点名）

- **结构**：左列为目标专利独权拆分后的原子特征清单（`F1, F2, ...`），右列为对比文件 / 竞品产品 / 标准文档的逐格对应证据（含逐字引文与出处位置），末列标明覆盖强弱（完全公开 / 隐含公开 / 差异特征 / 证据不足）。
- **边界**：明确声明“底稿仅供研发与代理师/律师复核，不构成侵权、无效或 FTO 法律意见”。
- **上游工具直调**：
  - 检索与审计校验脚本：`upstream/cyy1018abc-kyy_patent-research-skill/audit/scripts/validate_findings.py`、`validate_ledger.py`
  - 著录检索与对照表子技能：`upstream/handsomestWei_patent-disclosure-skill/skills/patent-search/SKILL.md`、`.../patent-chart/SKILL.md`

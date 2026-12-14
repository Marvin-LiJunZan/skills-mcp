# Universal Patent Skill（通用专利与知识产权全栈技能总成）

本目录将 **4 个 GitHub 顶级开源专利 Skills** 与 **3 个本地已有专利/软著 Skills** 整合为一个统一入口的通用专利技能包。

## 整合来源清单（7 合 1）

### 一、GitHub 上游仓库（存放于 `upstream/`）
1. **`handsomestWei/patent-disclosure-skill`** → `upstream/handsomestWei_patent-disclosure-skill/`
   - 中国专利全生命周期 10 大子技能：交底、申请文件四件套、发明分案、案卷一条龙、专利蒸馏、著录/海外检索、专利解读、对照表、专利地图、OA 答复、政策简报、1+N 专利围栏。
2. **`cyy1018abc-kyy/patent-research-skill`** → `upstream/cyy1018abc-kyy_patent-research-skill/`
   - 工业级检索与审校体系：`discovery / research / drafting / audit` 四模块、覆盖率台账、专职证伪对抗验证、三态结论契约、数值 A/B/C 溯源。
3. **`ichen-dev/patent-writing-skill`** → `upstream/ichen-dev_patent-writing-skill/`
   - 企业八节表格交底书自动化：固定 Word 模板填表、【】标准引导语门禁、Mermaid→高分辨率 PNG 自动嵌表、无 LaTeX 乱符强制约束。
4. **`RobThePCGuy/Claude-Patent-Creator`** → `upstream/RobThePCGuy_Claude-Patent-Creator/`
   - 海外专利全栈：USPTO（MPEP / 35 USC 112 / 37 CFR）、EPO（EPC Art. 84）、PCT 国际申请、BigQuery 全球检索与国际附图规范。

### 二、本地联动技能（位于 `../` 同级目录）
5. **`../nature-skills-upstream/skills/nature-paper-to-patent/`**：学术论文转中国发明专利五书 + `validate_patent_draft.py`。
6. **`../Light-skills/skills/light-patent-disclosure/`**：代码/项目证据包（SHA-256）+ Claim Ladder + `disclosure_gate.py`。
7. **`../patent-disclosure-skill/`**：CNIPA 发明/实用新型法定边界 + CPCC R11 软著网申 60 页源码与字数校验工具链。

## 日常使用与更新

- **直接触发**：向 AI 助手提出专利审稿、撰写、查新、审计、OA 答复、海外申请或软著协同任务，AI 将读取 [SKILL.md](SKILL.md) 按路由表自动加载对应规范与脚本。
- **一键更新上游仓库**（Windows PowerShell）：
  ```powershell
  powershell -ExecutionPolicy Bypass -File scripts/update_upstreams.ps1
  ```

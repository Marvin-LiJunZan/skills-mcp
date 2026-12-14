# 04 · 海外专利（USPTO / EPO / PCT）撰写与合规要点

> 提炼自 `upstream/RobThePCGuy_Claude-Patent-Creator/`，用于中国申请人进行 PCT 国际申请、进入美国（USPTO）或欧洲（EPO）国家阶段时的前置合规检查。

---

## 一、美国专利（USPTO · 35 U.S.C. & MPEP）核心注意点

1. **客体适格性（35 U.S.C. § 101 / Alice 两步法）**
   - 软件/AI 发明极易被发 § 101 抽象概念驳回；
   - 应对策略：在说明书与权项中明确将算法集成到**具体的实际技术应用（Practical Application）**中，强调对计算机/感知/工程系统本身性能的改进（如降低误检、消除伪梯度、减少重复编码算力开销），避免写成纯数据处理或商业逻辑。
2. **明确性与书面描述（35 U.S.C. § 112(a)/(b)）**
   - 严格检查 **Antecedent Basis**（首次用 `a / an`，后续必须用 `the / said`）；
   - 避免相对模糊词（`about`, `substantially`, `optimal`, `efficient`）无边界定义；
   - 若使用功能性限定（`means for ...` / `module configured to ...`），须防触发 § 112(f) 手段加功能限定，说明书必须披露对应的具体算法流程与硬件处理器结构。
3. **形式规范（37 CFR）**
   - 摘要严格 **≤ 150 英文词**，单段撰写，不得含商业吹嘘或权项法律术语（如 `means`, `said`）；
   - 附图需符合 37 CFR 1.84 黑白线条、页边距与清晰标号规范。

---

## 二、欧洲专利（EPO · EPC）核心注意点

1. **清晰性与支持（Art. 84 EPC）**：EPO 对权利要求字面清晰度与“本质特征（Essential Features）”要求极严，独立权利要求必须包含解决技术问题的全部必要特征。
2. **修改超范围（Art. 123(2) EPC，严于中美）**：
   - EPO 严格执行“直接且毫无疑义（Directly and Unambiguously）”标准，**极易因“中间概括（Intermediate Generalization）”被驳回**——即不可从某一具体实施例中单独抽出一项特征加进独权而省略同实施例中的紧密关联特征。
   - **撰写对策**：撰写中国在先申请（优先权文本）时，就在说明书中显式写明各优选特征可单独或任意组合实施！
3. **创造性（Art. 56 EPC，问题-解决方案法 PSA）**：强调“技术特征”对“技术问题”的贡献；非技术特征（纯行政/商业/纯数学呈现）不计入创造性贡献。

---

## 三、PCT 国际申请与上游子技能直调

- **优先权窗口**：自中国首次申请日起 **12 个月内**提出 PCT 国际申请或巴黎公约海外申请（注意提前办理**保密审查**，中国完成的发明向外国申请前必须经 CNIPA 保密审查！）。
- **上游子技能入口**（按需 `Read`）：
  - USPTO 权项分析：`upstream/RobThePCGuy_Claude-Patent-Creator/skills/patent-claims-analyzer/SKILL.md`
  - USPTO 全文审稿：`upstream/RobThePCGuy_Claude-Patent-Creator/skills/patent-reviewer/SKILL.md`
  - EPO 分析与检索：`upstream/RobThePCGuy_Claude-Patent-Creator/skills/epo-patent-analyzer/SKILL.md`、`.../epc-search/SKILL.md`
  - PCT 国际申请：`upstream/RobThePCGuy_Claude-Patent-Creator/skills/pct-application/SKILL.md`
  - 全球 BigQuery / 先行技术检索：`upstream/RobThePCGuy_Claude-Patent-Creator/skills/prior-art-search/SKILL.md`

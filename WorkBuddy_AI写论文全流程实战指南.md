# WorkBuddy × 科研 Skills 全栈 AI 写论文实战指南

> **核心定位**：结合腾讯 **WorkBuddy（桌面端多智能体工作台）** 的本地文件操控、分层记忆机制（`MEMORY.md`）、原位 Office/PDF 编辑能力，以及本仓库挂载的 **50 个学术科研专属 Skills + MCP 工具链（含广工大知网 `cnki-mcp`、CCC 顶刊绘图、Vivid 架构图、281 万词去 AI 味、PaperJury 模拟审稿等）**，打造从“灵感破题 → 中外文献深挖 → 实验分析 → 顶刊配图 → 去 AI 味撰写 → Word/LaTeX 原位排版 → 模拟审稿选刊”的闭环流水线。

---

## 一、 外部主流方案调研：为什么大家都在用 WorkBuddy 写论文？

结合近期学术圈与技术社区关于 **WorkBuddy（底层同源 OpenClaw / CodeBuddy 架构）** 辅助写论文的最佳实践资料，用 WorkBuddy 写论文之所以比普通网页版 ChatGPT / Claude 强得多，核心在于以下 **四大杀手锏**：

1. **项目级持久记忆（`MEMORY.md`），彻底告别“长文失忆与符号打架”**
   - 普通网页聊天写到第 4 章 Method/Experiments 时，AI 往往已经忘了第 1 章定义的符号体系和核心创新点。
   - WorkBuddy 支持读取全局（`~/.workbuddy/USER.md`、`SOUL.md`）与项目目录（`.workbuddy/memory/` 或项目根目录 `MEMORY.md`）。把**研究假设、数学符号表、核心实验数值、目标期刊缩写**写进 `MEMORY.md`，WorkBuddy 每次对话都会自动加载，跨会话永不跑偏。
2. **原生本地 Office / PDF 原位读写（无需反复复制粘贴）**
   - WorkBuddy 内置了 `workbuddy-local-office-edit`（基于 `edsdk.py`）、`workbuddy-pdf`、`workbuddy-docx` 和 `workbuddy-sheetagent`。
   - 它能**直接读取并原位修改**你电脑上的 `.docx` 论文草稿、`.xlsx` 实验数据表、`.pptx` 架构图以及下载好的 `.pdf` 文献，还能把 PDF/Word 页面渲染成高清图片做**视觉排版自检**。
3. **50+ 科研专属 Skills 一键挂载，分工扮演“虚拟课题组”**
   - 单一 Prompt 让 AI 写整篇论文必出“水文”。高阶玩法是在 WorkBuddy 中按阶段调用不同专精的 `SKILL.md`：有的负责**毒舌挑刺（Critique）**，有的负责**广工大知网下论文（CNKI）**，有的负责**Nature/CCC 风格配图与原生 PPTX 架构图**，有的专门负责**擦除大模型的 AI 腔调（去 AI 味）**。
4. **多窗口 / 专家团协同（Expert Team）**
   - 可以在 WorkBuddy 中同时开启多个会话窗口，针对同一个论文文件夹协同作业：窗口 A 跑 Python 实验脚本出图，窗口 B 读 PDF 文献写综述，窗口 C 扮演 Reviewer 审查逻辑漏洞。

---

## 二、 环境打通：已为您自动挂载 50 个科研 Skills 到 WorkBuddy

此前我们的学术技能主要挂载在 `.codex/skills` 下，而您电脑上的 WorkBuddy（`C:\Program Files\WorkBuddy`）默认扫描的是 `C:\Users\12830\.workbuddy\skills`。

**现已通过目录联接（Junction）将仓库内 50 个核心科研与写作 Skills 全部同步挂载至 `C:\Users\12830\.workbuddy\skills\`**，打开 WorkBuddy 即可直接识别调用！

### 已挂载至 WorkBuddy 的核心技能矩阵一览

| 阶段分类 | 挂载在 `~/.workbuddy/skills/` 的技能名称 | 核心功能说明 |
| :--- | :--- | :--- |
| **0. 总控与记忆管理** | `light-orchestrator`, `light-memory-pm`, `light-project-structure`, `ccc-research-workflow` | 论文项目目录初始化、自动维护 `MEMORY.md` 进度看板、多阶段任务分发 |
| **1. 选题孵化与毒舌证伪** | `light-idea-generation`, `light-idea-critique`, `spark-to-paper-skills`, `paper-novelty-design` | 头脑风暴破题、五维新颖性打分、扮演刻薄审稿人提前枪毙伪创新 |
| **2. 中外文献检索与下载** | `ccc-literature-scout`, `cnki-search`, `explore-cnki-view`, `light-literature-search`, `literature-review-workflow`, `workbuddy-pdf` | OpenAlex/Semantic Scholar 英文检索 + **广工大知网 `gdut` 机构号检索与 PDF/CAJ 自动转码下载** + PDF 精读提取 |
| **3. 实验代码与数据分析** | `light-experiment-coding`, `light-data-engineering`, `light-result-analysis`, `workbuddy-sheetagent` | 实验脚本编写、消融实验设计、显著性检验（$p$-value / 误差棒）、Excel 数据表清洗 |
| **4. 顶刊配图与可编辑架构图** | `scientific-figure-director`, `ccc-academic-figure-style`, `vivid-architecture-diagram-skill`, `vivid-figure-skill`, `fig-analyze`, `fig-draw`, `fig-pptx`, `light-figure` | 先做全篇图表证据链规划，再出 CCC/Nature 级数据图，以及 **196 套模板支撑的 A/B 双候选科研架构图 + 原生可拖拽 `.pptx`** |
| **5. 论文撰写与强力去 AI 味** | `light-paper-writing`, `ccc-author-guide`, `claude-scientific-writer`, `anti-defensive-writing`, `lieflat-less-ai-tone`, `human-writing`, `humanizer` | IMRaD 分段撰写、混凝土/土木工程顶刊规范、**消除防御性废话**、**基于 281 万词库的学术去 AI 味润色** |
| **6. 排版转换与引用防幻觉** | `workbuddy-local-office-edit`, `workbuddy-docx`, `tex-to-word-converter`, `latex-document-skill`, `light-typesetting`, `light-citation`, `cite-verify`, `reference-checker` | 本地 Word `.docx` 原位修改、LaTeX 与 Word 双向高质量转换、**参考文献真实性逐条核验（0 幻觉）** |
| **7. 模拟审稿、选刊与返修** | `paperjury`, `journal-recommender`, `light-venue-matching`, `light-review-rebuttal`, `light-consistency` | 多智能体模拟 3 位审稿人 + 领域主席辩论打分、目标期刊匹配推荐、生成逐条 Rebuttal 审稿回复信 |

---

## 三、 WorkBuddy 写论文全流程 7 步实战 SOP（附直接可用 Prompt）

### 第 0 步：建立论文工作区与 `MEMORY.md`（防失忆基石）

在开始写一篇新论文前，先新建一个专门的论文文件夹（例如 `D:\Papers\2026_UHPC_Grouting_Fatigue`），在 WorkBuddy 中点击 **“打开文件夹”** 进入该目录，发送以下指令初始化记忆库：

> **📋 复制到 WorkBuddy 的 Prompt：**
> ```text
> 请调用 light-project-structure 和 light-memory-pm 技能，为我初始化当前论文工作区。
> 我的论文主题是：【多壁碳纳米管与PVA纤维协同增强海上风电超高强灌浆料的抗疲劳机理与尺寸效应】
> 目标期刊是：【Cement and Concrete Composites (CCC) 或 Construction and Building Materials】
> 请在工作区生成标准目录结构，并创建 MEMORY.md，把以下固定约束写入记忆库：
> 1. 固定术语与符号表（如 MWCNTs 掺量符号、PVA 体积率符号、Weibull 疲劳寿命分布参数）；
> 2. 所有 Python 脚本统一使用环境：C:\JunzanLi_project\skills_mcp\python\envs\ccc-docling\Scripts\python.exe；
> 3. 每次完成一个章节或实验表后，自动更新 MEMORY.md 中的结论摘要，严禁后续章节篡改已锁定的实验数值。
> ```

---

### 第 1 步：选题打磨与审稿人级“毒舌证伪”（Idea & Critique）

不要一上来就写正文！先用 `light-idea-generation` 发散，立刻用 `light-idea-critique` 或 `paper-novelty-design` 自我攻击，把逻辑漏洞堵在动笔之前。

> **📋 复制到 WorkBuddy 的 Prompt：**
> ```text
> 请先后调用 light-idea-generation 和 light-idea-critique 技能：
> 1. 基于当前 MEMORY.md 中的研究背景，帮我提炼 3 个能投递中科院一区顶刊（如 CCC）的核心科学问题（Research Questions）和方法论创新点（Contributions）。
> 2. 随后立即切换为最严苛的一区审稿人视角（light-idea-critique），对这 3 个创新点进行无情挑刺：指出哪些属于“A+B 简单拼凑（Incremental work）”、哪些缺乏微观机理支撑，并给出如何将“工程配比试验”拔高为“多尺度本构/损伤演化机理”的改进方案。
> ```

---

### 第 2 步：中外文文献检索、广工大知网 PDF 自动下载与文献矩阵

同时调动英文检索与我们已经配好的 **广东工业大学知网专属环境（`gdut` Profile）**，把近 5 年中外文顶刊和博硕士论文一网打尽，并用 `workbuddy-pdf` 提取对比表。

> **📋 复制到 WorkBuddy 的 Prompt：**
> ```text
> 请结合 ccc-literature-scout、cnki-search 和 workbuddy-pdf 技能执行文献调研：
> 1. 英文文献：检索 2021-2026 年 Cement and Concrete Research、CCC、CBM 等期刊上关于海上风电灌浆料（Offshore wind turbine grouted connection）与纳米/纤维混杂改性的高被引论文（提取真实 DOI 和关键结论）。
> 2. 中文知网文献：使用 C:\JunzanLi_project\skills_mcp\python\envs\ccc-docling\Scripts\cnki-mcp.exe（--profile gdut）检索知网相关核心论文与名校硕博论文，将关键文献下载到 ./01_literature/pdfs/ 目录（若为 CAJ/KDH 自动调用 caj2pdf 转为标准 PDF）。
> 3. 调用 workbuddy-pdf 读取已下载的 PDF 全文，在 ./01_literature/literature_matrix.xlsx 中生成“作者-年份-胶凝体系-纤维掺量-抗压/抗折强度-核心机理-局限性”文献对比矩阵，并据此撰写 Related Work 的研究空白（Research Gap）。
> ```

---

### 第 3 步：实验数据分析、消融对比与表格生成（Data & Experiments）

把原始试验数据（CSV / Excel）丢进工作区，让 WorkBuddy 调用本地 Python 算出统计指标并生成三线表。

> **📋 复制到 WorkBuddy 的 Prompt：**
> ```text
> 请调用 light-result-analysis 和 workbuddy-sheetagent 技能，读取 ./02_data/ 下的原始试验数据表：
> 1. 统计各配合比在 1d、7d、28d 的抗压、抗折、劈裂抗拉强度均值、标准差与变异系数（CV），计算尺寸效应换算系数，并进行 ANOVA 显著性检验。
> 2. 找出规律反常的数据点或非单调变化趋势，结合水泥水化与纤维团聚效应给出合理的物理机理解释。
> 3. 将整理好的出版级三线表导出到 ./02_data/processed_tables.xlsx，并把关键数值锁定写入 MEMORY.md。
> ```

---

### 第 4 步：顶刊级全套配图与原生可编辑 PPTX 架构图（Figures & Vivid Diagram）

这是决定论文颜值的核心环节！采用 **“先规划证据链 $\to$ 再画数据图 $\to$ 最后出可编辑 PPTX 框架图”** 的三级流水线：

> **📋 复制到 WorkBuddy 的 Prompt（规划 + 数据图）：**
> ```text
> 1. 请先调用 scientific-figure-director 技能，根据我们的研究故事线，规划全篇论文的 6-8 张核心图表（Figure Plan），明确每张图回应哪个科学问题，拒绝任何冗余凑数的图。
> 2. 调用 ccc-academic-figure-style 技能，使用 C:\JunzanLi_project\skills_mcp\python\envs\ccc-docling\Scripts\python.exe 运行绘图脚本，严格按照中科院一区 CCC 期刊规范（Okabe-Ito 色盲安全配色、Arial 字体、300 DPI PNG + 矢量 PDF、带误差棒与显著性标记）绘制实验数据对比图与 SHAP 特征归因图。
> ```

> **📋 复制到 WorkBuddy 的 Prompt（A/B 双候选架构图 + 原生可编辑 PPTX）：**
> ```text
> 请调用 ccc-academic-figure-style（Section 10）与 vivid-architecture-diagram-skill 技能，为本文第 2 章绘制一张顶刊级“多尺度试验与机理分析总体技术路线图（Overall Framework）”：
> 1. 先从 vivid-illustration-skill 的 196 套模板中检索最匹配的 3 套参考模板；
> 2. 生成 Layout A（横向多阶段流水线）和 Layout B（自顶向下多尺度耦合架构）两套高分辨率候选图（SVG + 300 DPI PNG）；
> 3. 同时生成一份原生可编辑的 PowerPoint 文件（framework_editable.pptx），保证每个模块框、箭头和文字在 PPT 中都能独立拖拽和改字！
> ```

---

### 第 5 步：IMRaD 分段撰写、反防御性写作与 281 万词库“去 AI 味”

**核心铁律**：永远按 `Methodology` $\to$ `Results & Discussion` $\to$ `Introduction` $\to$ `Abstract & Conclusion` 的顺序分段写，每写完一节立刻过一遍 **`anti-defensive-writing`（删废话）+ `lieflat-less-ai-tone`（去 AI 腔）**。

> **📋 复制到 WorkBuddy 的 Prompt（以撰写与去 AI 味为例）：**
> ```text
> 请依次调用 light-paper-writing、anti-defensive-writing 和 lieflat-less-ai-tone 技能，撰写并精修本文的 Section 3 (Results and Discussion)：
> 1. 初稿撰写（light-paper-writing + ccc-author-guide）：严格对齐 MEMORY.md 中的实验数值和图表编号，遵循“现象观测 → 数据量化对比（带具体百分比增幅）→ 微观物理/化学机理归因 → 与前人文献对比”的四步论证法。
> 2. 消除防御性句式（anti-defensive-writing）：删掉所有由于不自信产生的冗余铺垫（如 "It is worth noting that...", "To the best of our knowledge, although..." 等无效免责声明），让观点直截了当。
> 3. 强力去 AI 味（lieflat-less-ai-tone）：对照 281 万词学术语料库规则，彻底清除 "delve into", "pivotal", "testament", "underscore", "Crucially", "Not only... but also..." 等典型大模型高频套话，禁止机械排比句和空洞拔高，改写为自然、紧凑、地道的母语学者学术英语。
> ```

---

### 第 6 步：本地 Word / LaTeX 原位修改与参考文献 100% 验真

写好的内容可以直接写入你的本地 Word 文档（`.docx`）或 LaTeX 源码，并用 `cite-verify` 杜绝任何一条虚假文献。

> **📋 复制到 WorkBuddy 的 Prompt：**
> ```text
> 1. 请调用 cite-verify 和 light-citation 技能，扫描全文所有引用文献，联网核对每一篇参考文献的标题、作者、期刊名、年份、卷期页码和 DOI 是否真实存在，严禁出现任何一条 AI 编造的幻觉文献！
> 2. 请调用 workbuddy-local-office-edit（或 tex-to-word-converter）技能，将精修定稿后的章节内容与高清配图直接原位更新到本地 Word 稿件 ./manuscript_v1.docx 中，并调用 workbuddy-pdf / LibreOffice 导出预览图检查排版是否有文字截断或公式乱码。
> ```

---

### 第 7 步：投稿前多智能体陪审团（PaperJury）模拟审稿与选刊推荐

在真正点击投稿系统（Editorial Manager）之前，先让 WorkBuddy 里的 **`paperjury`** 给你来一场真刀真枪的同行评审：

> **📋 复制到 WorkBuddy 的 Prompt：**
> ```text
> 请调用 paperjury 和 journal-recommender 技能，对当前完整手稿 ./manuscript_v1.docx 进行投稿前终审：
> 1. 启动 PaperJury 陪审团：分别扮演 Reviewer 1（关注方法论与力学推导严密性）、Reviewer 2（关注试验设计、统计显著性与工程应用价值）、Reviewer 3（挑剔图表规范与英文表达）以及 Area Chair（领域主席），输出结构化审稿报告与 Major/Minor Revision 修改清单。
> 2. 启动 journal-recommender：根据本文的创新度、主题契合度、中科院分区与审稿周期，推荐最适合投递的 3-5 本 SCI 期刊（标注 JCR/中科院分区、影响因子、平均一审周期），并自动起草针对首选期刊主编的 Cover Letter、Highlights（每条严格 ≤ 85 字符）和 Declaration of Interest。
> ```

---

## 四、 高手进阶技巧：如何让 WorkBuddy 越用越懂你的学术风格？

1. **把你的代表作喂给 `SOUL.md` / `USER.md`**
   - 你可以让 WorkBuddy 读取你过去发表过的 2~3 篇最满意的中英文论文，要求它总结你的**行文习惯、常用过渡句式、图表排版偏好**，写入 `C:\Users\12830\.workbuddy\USER.md`。以后它写的每一段话都会自带你的个人学术印记。
2. **善用“双模型交叉互搏”**
   - 在 WorkBuddy 中，可以用擅长长文逻辑的 Claude / DeepSeek 负责撰写初稿与代码编写，再用另一个窗口调用 `paperjury` 和 `lieflat-less-ai-tone` 进行批判和润色，“左右互搏”出来的稿件质量远超单次生成。
3. **随手把踩坑经验沉淀进 Skill**
   - 如果某本期刊（或你的导师）有特殊的格式癖好（比如“表头必须左对齐”、“水泥配比表必须写水胶比 w/b 而不是 w/c”），直接告诉 WorkBuddy：*“请把这条规范永久追加到 `ccc-author-guide` 或当前项目的 `MEMORY.md` 中”*，真正实现越用越顺手。

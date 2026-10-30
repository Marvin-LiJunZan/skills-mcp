# CCC 论文框架图、技术路线图与系统架构图规范 (Vivid & Academic-Figure 融合指南)

本参考指南定义了在 **CCC 学术图表体系 (`ccc-academic-figure-style`)** 下绘制**论文总体研究框架图 (Research Framework / Technical Route)**、**物理机理耦合示意图 (Physical Mechanism Coupling Diagram)** 与 **深度学习/混合模型系统架构图 (Model / Pipeline Architecture)** 的完整标准与工具链。

本规范深度整合了以下两大架构图引擎，并针对土木、岩土、建筑材料与工程力学顶刊（如 *Cement and Concrete Composites*, *Cement and Concrete Research*, *Computers and Geotechnics*, *Automation in Construction*, *Engineering Structures*）的审稿要求进行了定制：
1. **[`vivid-architecture-diagram-skill`](file:///C:/JunzanLi_project/skills_mcp/skills/vivid-illustration-skill/channels/vivid-architecture-diagram-skill/SKILL.md)**（隶属 [`vivid-illustration-skill`](file:///C:/JunzanLi_project/skills_mcp/skills/vivid-illustration-skill/SKILL.md)）：提供 **196 套可复用 SVG 科研架构资产库**、**A/B 双候选独立生成与对照流程**、**语义色板映射 (`semantic_palette`)** 以及 **原生可编辑 PowerPoint (`.pptx`) + `.svg` + `.pdf` 工业级导出管线**。
2. **[`academic-figure-skills`](file:///C:/JunzanLi_project/skills_mcp/skills/academic-figure-skills/SKILL.md)**：提供 **LaTeX TikZ 矢量编译**、**Draw.io (`.drawio`) 原生 XML 构建**、**HTML/Tailwind 高精度卡片排版**与 **Python 现代矢量绘制**。

---

## 1. 核心路由决策树 (Architecture Routing Decision Tree)

当用户要求绘制“论文框架图”、“技术路线图”、“模型架构图”或“机理耦合图”时，按以下优先级选择执行通道：

| 需求场景 | 首选工具通道 | 交付物标准 |
| :--- | :--- | :--- |
| **顶刊/顶会复杂系统架构、多模块神经网络、物理信息融合架构 (PINN / Hybrid ML)** | **通道 A：Vivid 196 套 SVG 资产库 + A/B 双候选管线**<br>(`vivid-architecture-diagram-skill`) | `comparison.html` (A/B 对照) $\to$ 选定后一键导出 **原生可编辑 `.pptx` + 原生 `<text>` `.svg` + 矢量 `.pdf` + 600 DPI `.png`** |
| **CCC 工程论文总体技术路线图 (Stage I $\to$ II $\to$ III)、物理-数据双流耦合精准对齐框图** | **通道 B：Python 精确几何矢量引擎 + 原生可编辑 PPTX 双引擎**<br>(`matplotlib.patches.FancyBboxPatch` + `python-pptx` 原生 MSO Shapes) | 零重叠网格校验 **`.pdf` + 600 DPI `.png` + `svg.fonttype='none'` `.svg` + 原生编组 `.pptx`** |
| **LaTeX 源码深度内嵌、数学公式密集型控制框图/算法流程图** | **通道 C：LaTeX TikZ / PGFPlots 通道**<br>(`academic-figure-skills` TikZ 引擎 + `C:\texlive\2025\bin\windows\xelatex.exe`) | 独立可编译 `.tex` 源码 + 矢量 `.pdf` + 高清 `.png` |
| **需要用户在 Draw.io / Visio 中拖拽微调的流程图** | **通道 D：Draw.io 原生 XML 通道**<br>(`vivid-illustration-skill/drawio` 或 `academic-figure-skills`) | `.drawio` 源文件 + 导出 `.pdf` / `.svg` / `.png` |

---

## 2. CCC 工程顶刊框架图专属叙事与美学铁律 (CCC Architecture Design Rules)

无论使用上述哪条通道，所有进入 CCC 体系的框架图/架构图必须严格遵守以下 **6 条反 AI 味与工程严谨性铁律**：

1. **工程平实命名原则（严禁玄学/夸张 AI 造词）**：
   - 模块标题必须使用本学科公认的平实工程与算法术语，例如：`Stage I: Geotechnical Database & Preprocessing`、`Stage II: Copula Joint Tail Dependence`、`Stage III: Physics-Constrained Optimization`。
   - **严禁**出现“Cosmic Nexus”、“Quantum Leap”、“Hyper-Intelligent Brain”、“Magic Fusion”等无实质物理或数学定义的夸张词汇。
2. **显式张量维度与物理量符号闭环 (Explicit Dimensions & Physical Symbols)**：
   - 架构图中的每一条主干数据流箭头旁，建议标注**张量形状**或**物理变量符号**，例如 $\mathbf{X} \in \mathbb{R}^{N \times 6}$、$(\gamma, c, \varphi, u_w)$、$F_s(\mathbf{x})$、$\mathcal{L}_{\mathrm{total}} = \mathcal{L}_{\mathrm{MSE}} + \lambda_{\mathrm{phy}}\mathcal{L}_{\mathrm{mono}}$，让审稿人一眼看清输入、中间特征与输出的数学映射关系。
3. **CCC 双范式语义配色兼容 (Semantic Palette Alignment)**：
   - **范式一（硬核工科黑白灰 + 单一焦点色）**：容器底色使用 `#FFFFFF`、`#F8FAFC`、`#F1F5F9`，边框使用 `#1E293B` / `#475569`，仅在**本文核心创新模块**使用柔和语义高亮（如浅金底 `#FFFBEB` + 深琥珀边 `#B45309`，或浅蓝底 `#EFF6FF` + 钢蓝边 `#1D4ED8`）。
   - **范式二（CCC 蓝红六阶协调色系）**：从经典六阶色卡 `['#012F49', '#003047', '#669ABA', '#FEC211', '#C11221', '#780001']` 衍生出低饱和容器背景色（`tone: 0.82 ~ 0.90`）与高对比度边框色（`tone: 0.0`），确保打印成黑白时仍可通过边框实虚线与灰度层级清晰分辨。
4. **字体与字号层级规范 (Typography Hierarchy)**：
   - 英文统一使用 `Times New Roman`（契合 Elsevier / CCC 正文）或 `Arial` / `Helvetica`（契合 *Nature* 子刊风格），同一张图内主字体族不得超过 1 种（数学公式使用 STIX / Computer Modern 斜体）。
   - 字号严格分三级：阶段横幅标题 `10–11 pt Bold` $\to$ 子模块标题 `8.5–9.5 pt Bold` $\to$ 公式与注释正文 `7.5–8.5 pt Regular`。实际缩放至论文单栏（`85 mm`）或双栏（`175 mm`）宽度时，最小文字不得小于 `6.5 pt`。
5. **正交路由与零碰撞刚性约束 (Orthogonal Routing & Zero Overlap)**：
   - 模块之间的连接线优先采用**正交折线 (Orthogonal Elbow Connectors)** 或带精确弧度的平滑三次贝塞尔曲线；
   - **严禁**任何文字穿过边框线、严禁箭头穿过文字标签、严禁子模块超出父容器边界。
6. **真矢量与原生可编辑交付 (True Editable Vector Delivery)**：
   - `.svg` 导出时必须保留原生 `<text>` 节点（Matplotlib 中强制设置 `plt.rcParams["svg.fonttype"] = "none"`），严禁将文字转为不可编辑的 `<path>` 轮廓；
   - `.pptx` 导出时必须是由原生 PowerPoint 形状（Shapes）、原生文本框（TextFrames）和具名逻辑组（Named Groups）构成的**真可编辑幻灯片**，严禁把整张位图贴进 PPT 冒充可编辑文件。

---

## 3. 通道 A：Vivid 196 套 SVG 资产库与 A/B 双候选标准工作流

### 3.1 环境配置与解释器路径
本机已完整配置 Vivid 架构图与原生 PPTX 转换所需的全部依赖（Playwright Chromium、PyMuPDF、python-pptx、Shapely、fontTools、lxml、pywin32）：
- **专用 Python 解释器**：`E:\Restored_work_apps\Python311\python.exe`
- **Vivid 技能根目录**：`C:\JunzanLi_project\skills_mcp\skills\vivid-illustration-skill`
- **架构图子技能入口**：[`channels/vivid-architecture-diagram-skill/SKILL.md`](file:///C:/JunzanLi_project/skills_mcp/skills/vivid-illustration-skill/channels/vivid-architecture-diagram-skill/SKILL.md)

### 3.2 四步标准执行指令

#### 第一步：检索 196 套 SVG 架构图资产库
按论文的方法拓扑结构关系（支持中文关键词，如 `分层`、`流水线`、`反馈`、`双路`、`编码`、`对比`、`控制器`）检索匹配度最高的模板（注意在 Windows PowerShell 中添加 `PYTHONIOENCODING="utf-8"`）：
```powershell
$env:PYTHONIOENCODING="utf-8"
E:\Restored_work_apps\Python311\python.exe "C:\JunzanLi_project\skills_mcp\skills\vivid-illustration-skill\scripts\search_architecture.py" "分层 流水线 反馈" --limit 8
```
或者列出全部 196 套资产：
```powershell
$env:PYTHONIOENCODING="utf-8"
E:\Restored_work_apps\Python311\python.exe "C:\JunzanLi_project\skills_mcp\skills\vivid-illustration-skill\scripts\prepare_architecture.py" --list
```
查看资产库索引：[`architecture/catalog.json`](file:///C:/JunzanLi_project/skills_mcp/skills/vivid-illustration-skill/architecture/catalog.json)。

#### 第二步：初始化工作副本与 A/B 双候选目录
选定资产编号（例如 `VA-012`）后，在目标论文的图表目录下初始化 A（保留原资产构图比例）与 B（按当前论文逻辑重组分区与流向）两个独立工作副本：
```powershell
E:\Restored_work_apps\Python311\python.exe "C:\JunzanLi_project\skills_mcp\skills\vivid-illustration-skill\scripts\prepare_architecture.py" VA-012 --out "<目标目录>/figures/framework/A"
E:\Restored_work_apps\Python311\python.exe "C:\JunzanLi_project\skills_mcp\skills\vivid-illustration-skill\scripts\prepare_architecture.py" VA-012 --out "<目标目录>/figures/framework/B"
```
- **A 路规范**：参考 [`architecture/paths/A.md`](file:///C:/JunzanLi_project/skills_mcp/skills/vivid-illustration-skill/architecture/paths/A.md)，保留主资产的视觉骨架、阅读路径与区域比例，替换文本、公式、图标与 CCC 语义配色。
- **B 路规范**：参考 [`architecture/paths/B.md`](file:///C:/JunzanLi_project/skills_mcp/skills/vivid-illustration-skill/architecture/paths/B.md)，复用主资产的精致部件与连接样式，根据工程论文的 Stage I / II / III 逻辑重新排布版面。
- **单候选快速模式**：若用户明确要求“直接生成 1 套最优方案”或修改已有架构图，则直接建立单个工作目录，无需强制跑双候选。

#### 第三步：语义配色映射与几何碰撞自检
在工作副本的 `example.json` 中配置 `color_roles`（详见 [`architecture/PALETTE.md`](file:///C:/JunzanLi_project/skills_mcp/skills/vivid-illustration-skill/architecture/PALETTE.md)），将容器填充与边框映射到 CCC 协调色板，并运行副本内的生成与几何审查脚本：
```powershell
E:\Restored_work_apps\Python311\python.exe "<工作副本目录>/generate.py"
```
若使用双候选模式，生成等宽对比网页供用户挑选：
```powershell
E:\Restored_work_apps\Python311\python.exe "C:\JunzanLi_project\skills_mcp\skills\vivid-illustration-skill\scripts\compare_architecture_candidates.py" --original "<目标目录>/figures/framework/original.png" --a "<目标目录>/figures/framework/A" --b "<目标目录>/figures/framework/B" --out "<目标目录>/figures/framework/comparison.html" --title "CCC Architecture Candidates"
```

#### 第四步：一键导出原生可编辑 PPTX + SVG + PDF
将选定的 SVG 转换为包含原生自由形状、原生文本框和具名逻辑组的 PowerPoint 文件（详见 [`architecture/PPTX.md`](file:///C:/JunzanLi_project/skills_mcp/skills/vivid-illustration-skill/architecture/PPTX.md)）：
```powershell
E:\Restored_work_apps\Python311\python.exe "C:\JunzanLi_project\skills_mcp\skills\vivid-illustration-skill\scripts\export_architecture_pptx.py" "<选定目录>/fig.svg" --out "<交付目录>/fig_architecture.pptx" --structure "<选定目录>/structure.json"
```
> **提示**：如本机安装了 Microsoft PowerPoint，可追加 `--office-verify` 参数自动执行 Office 重开渲染与视觉一致性核验。

---

## 4. 通道 B：CCC 工程多阶段技术路线图 Python + 原生 PPTX 黄金模板

对于需要**绝对精确网格对齐、显式数学公式排版、多阶段纵向/横向递进（如 Stage I $\to$ Stage II $\to$ Stage III）**的土木/岩土/材料工程论文，推荐采用 **Matplotlib 矢量排版 + `python-pptx` 原生形状同步生成** 的双轨脚本模式（参考实战范例：[`generate_scmr_architecture_v2.py`](file:///C:/JunzanLi_project/%E5%B2%A9%E5%9C%9F/SCMR_Kosmos%E6%94%B9%E8%BF%9B_20261027/02_figures/generate_scmr_architecture_v2.py) 与 [`generate_scmr_pptx.py`](file:///C:/JunzanLi_project/%E5%B2%A9%E5%9C%9F/SCMR_Kosmos%E6%94%B9%E8%BF%9B_20261027/02_figures/generate_scmr_pptx.py)）。

### 4.1 CCC 工程框架图标准语义色板 (Python 字典可直接复用)
```python
CCC_ARCH_PALETTE = {
    # 阶段一：数据采集、试验表征、物理先验输入 (Steel-Blue Slate)
    "stage1_bg": "#F8FAFC",
    "stage1_header": "#1E3A5F",
    "stage1_border": "#64748B",
    "stage1_card_fill": "#EFF6FF",
    "stage1_card_edge": "#2563EB",

    # 阶段二：核心物理耦合 / 概率建模 / 特征工程 (Teal / Cyan Engineering)
    "stage2_bg": "#F0FDF4",
    "stage2_header": "#0F766E",
    "stage2_border": "#0D9488",
    "stage2_card_fill": "#ECFEFF",
    "stage2_card_edge": "#0891B2",

    # 阶段三：核心创新模型 / 深度学习 / 物理引导网络 (Amber-Gold Highlight)
    "stage3_bg": "#FFFBEB",
    "stage3_header": "#B45309",
    "stage3_border": "#D97706",
    "stage3_card_fill": "#FEF3C7",
    "stage3_card_edge": "#B45309",

    # 阶段四：可解释性验证 / 工程输出 / 风险分级 (Crimson / Burgundy Accent)
    "stage4_bg": "#FEF2F2",
    "stage4_header": "#991B1B",
    "stage4_border": "#DC2626",

    # 通用文本与连接线
    "text_primary": "#0F172A",
    "text_secondary": "#334155",
    "arrow_main": "#1E293B",
    "arrow_physics": "#B45309",
}
```

### 4.2 强制导出设置（保证 SVG 文字可编辑与 PDF 字体内嵌）
```python
import matplotlib.pyplot as plt

plt.rcParams.update({
    "font.family": "serif",
    "font.serif": ["Times New Roman", "DejaVu Serif"],
    "mathtext.fontset": "stix",
    "svg.fonttype": "none",   # 关键：保留原生 <text> 标签，供 Illustrator / Inkscape / Vivid PPTX 转换器直接编辑文字
    "pdf.fonttype": 42,       # 关键：TrueType (Type 42) 字体内嵌，满足 Elsevier / Nature 出版印刷要求
    "ps.fonttype": 42,
})
```

---

## 5. 交付前必检清单 (Pre-Delivery Verification Checklist)

每次完成论文框架图/架构图生成后，必须逐项核对以下 6 点：
- [ ] **视觉审查**：使用 `read_file` 工具直接读取生成的 `.png` 渲染图，肉眼检查是否存在文字重叠、箭头穿字、公式截断或模块拥挤。
- [ ] **术语去 AI 味**：检查所有模块标题是否符合 CCC 工程论文规范，无夸张营销词汇。
- [ ] **数学符号一致性**：图内的符号（如 $c, \varphi, F_s, \theta_{ij}, \mathcal{L}$）与论文正文完全一致。
- [ ] **SVG 原生文本验证**：确认 `.svg` 文件中包含 `<text>` 节点而非全路径轮廓。
- [ ] **PPTX 真可编辑验证**：确认 `.pptx` 文件中的模块可单独选中移动、文字可直接双击修改。
- [ ] **四格式齐全交付**：同时向用户交付 `.pdf`（LaTeX 矢量插图）、`.png`（600 DPI 预览与 Word 插图）、`.svg`（矢量源码）和 `.pptx`（PowerPoint 原生可编辑文件）。

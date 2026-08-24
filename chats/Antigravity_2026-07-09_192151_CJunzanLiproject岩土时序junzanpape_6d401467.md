# [Antigravity IDE] 对话记录: C:\JunzanLi_project\岩土时序\junzan\paper\cas_mfpgarf_

- **平台 / 应用**: `Antigravity IDE`
- **会话 ID**: `6d401467-1ac2-4655-a1f0-00797dd790ac`
- **创建时间 (UTC+8)**: 2026-07-09 19:21:51
- **总步数 (Steps)**: 23

---

## 👤 用户提问 (2026-07-09 19:21:51)

C:\JunzanLi_project\岩土时序\junzan\paper\cas_mfpgarf_CN.tex 生成个摘要流程图给我，

---

## 🤖 Antigravity 助手回答 (2026-07-09 19:21:51)

<details><summary><b>🛠️ 工具调用详情 (点击展开)</b></summary>

**调用工具**: `view_file`
```json
{
  "AbsolutePath": "C:\\JunzanLi_project\\岩土时序\\junzan\\paper\\cas_mfpgarf_CN.tex",
  "EndLine": 800,
  "StartLine": 1,
  "toolAction": "读取TeX文件内容以分析摘要和流程",
  "toolSummary": "读取TeX文件"
}
```

</details>

---

## 🤖 Antigravity 助手回答 (2026-07-09 19:21:54)

Created At: 2026-07-09T11:21:54Z
Completed At: 2026-07-09T11:21:54Z
File Path: `file:///C:/JunzanLi_project/%E5%B2%A9%E5%9C%9F%E6%97%B6%E5%BA%8F/junzan/paper/cas_mfpgarf_CN.tex`
Total Lines: 586
Total Bytes: 52631
Showing lines 1 to 586
The following code has been modified to include a line number before every line, in the format: <line_number>: <original_line>. Please note that any changes targeting the original code should remove the line number, colon, and leading space.
1: \documentclass[a4paper,fleqn]{cas-sc}
2: 
3: \usepackage{amsmath,amssymb}
4: \usepackage{booktabs,threeparttable,multirow}
5: \usepackage{graphicx}
6: \usepackage{float}
7: \usepackage{hyperref}
8: \usepackage{enumitem}
9: \usepackage{eso-pic}
10: \usepackage[UTF8]{ctex}
11: \providecommand{\bibsep}{0pt}
12: \hypersetup{colorlinks=true,linkcolor=blue,citecolor=blue,urlcolor=blue}
13: \ExplSyntaxOn
14: \RenewDocumentCommand \dashrule { O{.4pt} m m }
15:  {
16:    \par\vspace{#2}\vspace{#3}
17:  }
18: \RenewDocumentCommand \maketitle {}
19:  {
20:    \ifbool { usecasgrabsbox }
21:      { \setcounter{page}{0}\thispagestyle{empty}\unvbox\casgrabsbox\pagebreak } { }
22:    \ifbool { usecashlsbox }
23:      { \setcounter{page}{0}\thispagestyle{empty}\unvbox\casauhlbox\pagebreak } { }
24:    \thispagestyle{empty}
25:    \ifbool{longmktitle}
26:     {
27:       \ifnum\theblind>0\relax \LongMaketitleBox[blind] \else \LongMaketitleBox \fi
28:       \ProcessLongTitleBox
29:     }
30:     {
31:       \ifnum\theblind>0\relax \MaketitleBox[blind] \else \MaketitleBox \fi
32:       \printFirstPageNotes
33:     }
34:    \normalcolor \normalfont
35:    \setcounter{footnote}{\int_use:N \g_stm_fnote_int}
36:    \renewcommand\thefootnote{\arabic{footnote}}
37:    \gdef\@pdfauthor{\infoauthors}
38:    \gdef\@pdfsubject{TabPFN slope stability reliability assessment}
39:    \ifbool{casreviewlayout}{\doublespacing}{}
40:  }
41: \ExplSyntaxOff
42: \makeatletter
43: \ExplSyntaxOn
44: \cs_set:Npn \ps@first
45:  {
46:    \let\@oddhead\@empty
47:    \let\@evenhead\@empty
48:    \cs_set_eq:NN \@oddfoot \__first_foot:
49:    \cs_set_eq:NN \@evenfoot \__first_foot:
50:  }
51: \ExplSyntaxOff
52: \makeatother
53: 
54: \begin{document}
55: \AddToShipoutPictureFG*{%
56:   \AtPageUpperLeft{\put(50,-66){\color{white}\rule{90pt}{24pt}}}%
57: }
58: \let\WriteBookmarks\relax
59: \def\floatpagepagefraction{1}
60: \shorttitle{基于TabPFN的边坡稳定性可靠性评估}
61: \shortauthors{李等}
62: 
63: \title[mode=alt]{基于TabPFN失稳概率与不确定性的边坡稳定性可靠性评估}
64: 
65: \author[1]{Junzan Li\protect\textsuperscript{, *}}
66: \author[1]{Jingwu Zhou}
67: \author[1]{Weiping Zhu}
68: \author[1]{Kaihua Liu\protect\textsuperscript{, **}}
69: 
70: \affiliation[1]{organization={广东工业大学土木与交通工程学院},
71:                 city={广州},
72: postcode={510006},
73: country={中国}}
74: 
75: \cortext[cor1]{第一作者负责数值实验与论文撰写。}
76: \cortext[cor2]{通信作者。}
77: 
78: \begin{abstract}
79: 边坡稳定性智能评估在防灾工程中具有高昂且不对称的错误成本，致命漏警（FN：将真实失稳误判为稳定）会导致严重的安全事故与伤亡，而虚警（FP）仅增加有限元复算开销（即 $FN \gg FP$）。传统基于数据驱动的分类器以及基于力学极限平衡的物理方法，在分类边界处极易发生“同质异构”的物理-数据集体失明，产生致命的黑天鹅漏警点。
80: 为此，本文基于由 897 组经典边坡样本组成的综合数据集，并经过 9 维几何与力学物理特征联合扩展（引入瑞典法、Bishop法、有限元法三个多保真物理安全系数特征），提出了一种基于三重不确定性量化的风险感知分层决策与主动安全分流框架（Risk-Aware Hierarchical Decision Framework）。本框架自适应融合模型犹豫度（$U_{\text{Model}}$）、几何流形未知度（$U_{\text{OOD}}$）以及自适应力学背离差（$U_{\text{Phys}}$）来定量计算安全风险指数（RI）。对于高风险边界困难工况（$RI \ge \tau$），自动分流（Safety Dispatch）至二级 Bishop 极限平衡与有限元法（FEM）进行物理复核，形成闭环的主动防灾体系。
81: 实验结果表明，在包含 180 个真实物理盲测样本的独立测试集上，各基模型在引入安全分流机制后，随着 Coverage 的递减，一级判定区的准确率与安全性均获得稳步拉升。以贝叶斯表格模型 TabPFN 为代表，仅需安全分流 5\% 的高危样本，一级判定区的准确率从 89.44\% 提升至 90.00\%（FN 降至 7）；安全分流 10\% 时，准确率为 89.44\%，但致命漏警数由 10 组显著降至 7 组，有效拦截了极限状态样本。而 XGBoost 与随机森林常规决策准确率分别由 92.22\% 与 90.00\%，在分流 10\% 时分别保持在 88.89\% 与 90.00\%，致命漏警 FN 分别降低至 7 与 9。
82: 此外，针对 6 类基模型的物理-数据协同校准（PSCC-DR）实证结果表明，协同校准对各类算法均表现出普适的概率边界纠偏功能。其中，TabPFN 协同校准后的致命漏警数由 10 组降低至 9 组，有效纠正了纯数据驱动在小样本决策时的物理边界模糊度。本研究表明，将不确定性量化与非对称风险拦截机制相结合，相比于单纯追求标称准确率，能为边坡防灾工程提供更为刚性与可落地的安全决策依据。
83: \end{abstract}
84: 
85: \begin{keywords}
86: 边坡稳定性 \sep TabPFN \sep 表格学习 \sep 不确定性分析 \sep 保形预测 \sep 工程决策
87: \end{keywords}
88: 
89: \maketitle
90: 
91: \section{引言}
92: \label{sec:intro}
93: 
94: 边坡稳定性评估与滑坡灾害预警是岩土工程与防灾减灾领域的核心科学问题。传统上，边坡稳定性评价主要依赖于物理力学模型，其中以Bishop圆弧条分法为代表的极限平衡法（Limit Equilibrium Method, LEM）\cite{Bishop1955SlipCircle,Cheng2007LEM}和基于有限元法（Finite Element Method, FEM）的强度折减法（Strength Reduction Method, SRM）\cite{Griffiths1999FEM,Zienkiewicz1975SRM}应用最为广泛。这些传统的力学模型具有严密的物理机制和明确的工程安全系数（Factor of Safety, $F_s$）解释\cite{Duncan1996Geotechnical,Wu2025ChartBased}。然而，在实际工程中，由于岩土体参数表现出强烈的非均质性、空间变异性及离散性\cite{Phoon1999COV}，加上野外勘察样本的局限性与气候变化等外部扰动的不确定性\cite{Tetteh2025Review}，单一的确定性安全系数往往难以全面、客观地反映边坡的真实稳定性概率。为此，学者们引入了概率与可靠性理论（如点估计法与随机分析等）\cite{Rosenblueth1975PointEstimate,Christian1994Reliability,Chakraborty2022Prob}，试图在力学机制中融入统计不确定性，但这类方法面临计算效率低、参数概率分布类型难以拟合以及对复杂边界捕捉能力不足等挑战。
95: 
96: 近年来，随着边坡监测技术与历史案例数据库的不断积累，数据驱动的机器学习（Machine Learning, ML）方法在边坡稳定性智能预测中得到了广泛应用。自Samui等\cite{Samui2008SVM}、Xue等\cite{Xue2014SVM}以及Zhao\cite{Zhao2016ANN}将支持向量机（SVM）和人工神经网络（ANN）引入该领域以来，机器学习在捕捉高维非线性关系方面的优势日益凸显\cite{Huang2013Review,Liu2014ELM}。随后，基于决策树的集成学习算法（如随机森林、XGBoost、LightGBM、CatBoost等）因在结构化表格数据上的强鲁棒性而逐渐成为主流预测模型\cite{Zhou2019GBM,Pham2021Ensemble,Lin2022EightEnsemble,Yadav2025Enhanced}。许多学者还引入了AutoML技术或各种启发式优化算法，以自动调整超参数并构建更加精准的分类与预警模型\cite{Ma2022AutoML,Cai2024CatBoost,Kurnaz2024AutoML,Zerouali2024DL}。为了将机器学习更好地融入工程代理分析，代理模型（Surrogate Models）也得到了重点探索\cite{Mitelman2023Surrogate}。然而，边坡岩土历史样本通常具有“中小规模”和“表格化”特征，现有的深度学习或树模型在小样本场景下易受划分偶然性、超参数敏感性以及决策边界过拟合的影响，在分类概率边界附近的泛化性能受限。近期，面向小样本表格数据的基础模型TabPFN展现出优异的零样本与小样本先验推理能力\cite{Hollmann2025TabPFN}，为解决这一瓶颈提供了全新的表格学习范式。
97: 
98: 尽管如此，在事关人命与重大财产安全的滑坡灾害控制中，单纯的数据驱动预测模型仍存在严重缺陷。机器学习模型在分类边界（例如失稳概率 $0.3 \le P_f \le 0.7$ 的中高不确定性地带）极易发生误判，这可能导致严重的灾害漏报或过度的工程设计成本\cite{Jaiswal2024Himalaya}。为了平衡安全性与经济性，将物理力学机制作为“安全兜底”融入数据驱动模型，构建物理信息机器学习（Physics-Informed Machine Learning, PIML）\cite{Yuan2025PIML}或进行置信度物理校准，成为岩土工程智能化的前沿趋势。此外，利用分割保形预测（Conformal Prediction）等不确定性量化工具\cite{Angelopoulos2021Gentle}为分类器提供严格的覆盖率保障与不确定性界限，能够为审慎的工程决策提供依据。然而，目前鲜有研究将先进的表格基础模型、边界不确定性量化以及传统物理力学机制有机结合以重构边坡安全决策。
99: 
100: 基于上述背景，本文提出了一种物理-数据协同驱动的置信度校准与决策重构（PSCC-DR）框架。首先，以经典圆弧滑动边坡数据集为基础，系统对比传统神经网络、树集成模型与TabPFN表格模型在边坡稳定性分类中的表现，以确定预测性能最优的TabPFN作为核心预测器。在此基础上，利用TabPFN输出的失稳概率 $P_f$ 定义边界不确定性指标 $U$，以此度量模型对具体样本分类的信心强弱。当模型对分类边界信心不足时，引入基于Bishop条分法的物理安全系数计算，通过设计的概率-不确定性物理门控协同机制，重构模型的决策边界并纠正误判。最后，提出概率-不确定性风险矩阵（PURM），将协同校准后的不确定性分类直接映射为直接设计、补充复核、加固与监测等具体的工程应用决策。
101: 
102: 本文其余部分的组织结构如下：第2节详细介绍边坡数据集来源与特征分布；第3节系统对比传统神经网络、树集成模型与TabPFN在稳定性预测中的性能表现；第4节阐述不确定性量化理论、PSCC-DR物理-数据协同校准框架的构建逻辑以及PURM风险决策矩阵的划分；第5节总结全文。
103: 
104: 
105: \section{数据集}
106: \label{sec:data}
107: 
108: \subsection{数据来源与变量}
109: 本文使用Ma等\cite{Ma2022AutoML}整理并公开的经典圆弧滑动边坡稳定性数据集，共包含897个样本，其中稳定样本311个，失稳样本316个，类别分布较为均衡。输入变量包括土体重度$\gamma$、黏聚力$c$、内摩擦角$\varphi$、坡角$\beta$、坡高$H$和孔隙水压力比$r_u$。输出标签为边坡状态，即Stable或Failure。数据集输入特征的所有6个物理特征变量在不同稳定状态下的分布直方图对比展示于图~\ref{fig:feature_distribution}，其 Pearson 相关性热力图如图~\ref{fig:feature_correlation} 所示。由图~\ref{fig:feature_correlation} 可知，土体重度 $\gamma$ 与坡高 $H$ 呈现出较强的正相关性（0.59），这与滑坡发生时土体自重应力随坡高增加而加剧的物理规律相契合。由图~\ref{fig:feature_distribution}(a)-(f) 可见所有6个变量在稳定（Stable）与失稳（Failure）状态下的明显分布差异：重度 $\gamma$ （图~(a)）和孔隙水压力比 $r_u$ （图~(f)）在两个状态下的整体概率密度分布较为接近，但在 $r_u$ 极高区域失稳占比有所增加；黏聚力 $c$ （图~(b)）与内摩擦角 $\varphi$ （图~(c)）等核心抗剪强度参数在 Stable 样本中均偏向高值区，而在 Failure 样本中在低强度区域堆积严重，这直接印证了土体抗剪强度参数对维持边坡稳定的控制性作用；坡角 $\beta$ （图~(d)）和坡高 $H$ （图~(e)）在不同状态下也有明显的分层，随着坡角与边坡高度的增加，由于下滑重力力矩加剧，边坡的失稳样本占比明显升高，完全契合岩土力学与边坡几何的经典物理规律。
110: 
111: \begin{table}[htbp]
112: \caption{边坡稳定性数据集主要特征统计}
113: \label{tab:feature_stats}
114: \begin{tabular}{ccccccc}
115: \toprule
116: 特征 & 单位 & 均值 & 标准差 & 最小值 & 中位数 & 最大值 \\
117: \midrule
118: $\gamma$ & $\text{kN/m}^3$ & 20.19 & 7.04 & 0.49 & 20.96 & 33.16 \\
119: $c$ & $\text{kPa}$ & 25.60 & 31.04 & 0.00 & 19.69 & 300.00 \\
120: $\varphi$ & $^\circ$ & 25.31 & 12.33 & 0.00 & 28.80 & 49.50 \\
121: $\beta$ & $^\circ$ & 32.60 & 13.71 & 0.30 & 34.98 & 65.00 \\
122: $H$ & $\text{m}$ & 90.29 & 120.14 & 0.02 & 45.80 & 565.00 \\
123: $r_u$ & -- & 0.25 & 0.26 & 0.00 & 0.25 & 1.00 \\
124: \bottomrule
125: \end{tabular}
126: \end{table}
127: 
128: \begin{figure}[htbp]
129: \centering
130: \includegraphics[width=0.98\textwidth]{figure/feature_distribution.png}
131: \caption{数据集变量分布直方图}
132: \label{fig:feature_distribution}
133: \end{figure}
134: 
135: \begin{figure}[htbp]
136: \centering
137: \includegraphics[width=0.52\textwidth]{figure/feature_correlation.png}
138: \caption{边坡数据集输入特征 Pearson 相关性热力图。}
139: \label{fig:feature_correlation}
140: \end{figure}
141: 
142: \subsection{数据预处理}
143: 为降低小样本划分带来的偶然性，本文采用分层交叉验证和独立测试集评价。对于ANN/MLP、1D-CNN等基于梯度优化的神经网络模型，输入特征使用训练集均值和标准差进行标准化：
144: \begin{equation}
145: \bar{x} = \frac{x \mathbin{\text{-}} \mu_{\mathrm{train}}}{\sigma_{\mathrm{train}}}.
146: \end{equation}
147: 其中$\mu_{\mathrm{train}}$和$\sigma_{\mathrm{train}}$分别为训练集的均值和标准差，以避免数据泄漏。对于随机森林、XGBoost、LightGBM、CatBoost和TabPFN等树模型或表格模型，这些模型对归一化不敏感，因此采用保留原始特征输入。为了消除模型在小样本场景下对特定数据集划分的过拟合，并确保泛化性能评价的统计可信度，本文在模型比较阶段采用了10次重复5折分层交叉验证（共50折独立拟合测试）机制，其具体划分比例与流程如图~\ref{fig:cv_schematic} 所示。
148: 
149: \begin{figure}[htbp]
150: \centering
151: \includegraphics[width=0.88\textwidth]{figure/cv_schematic.png}
152: \caption{10次重复5折分层交叉验证数据集划分方案及拟合流程示意图。}
153: \label{fig:cv_schematic}
154: \end{figure}
155: 
156: \section{候选模型与性能比较}
157: \label{sec:model_comparison}
158: 
159: \subsection{传统神经网络模型}
160: 传统神经网络模型通过多层非线性映射学习边坡输入参数与稳定状态之间的关系。本文纳入人工神经网络（Artificial Neural Network, ANN）和一维卷积神经网络（1D-CNN）作为两个神经网络对照基线\cite{LeCun1998GradientBased,Kiranyaz20211DCNN}，用以代表不同的网络层级结构及表格特征级联与交互提取策略。
161: 
162: 人工神经网络（ANN），通常指多层感知机（Multilayer Perceptron, MLP），是最经典的深度学习架构之一。对于输入的 $D$ 维特征向量 $\mathbf{x} = [x_1, x_2, \dots, x_D]^\top$（在此特征维数 $D=6$），一个包含两个隐藏层的全连接前向神经网络前向传播计算公式为：
163: \begin{equation}
164: \mathbf{h}^{(1)} = f(\mathbf{W}^{(1)} \mathbf{x} + \mathbf{b}^{(1)})
165: \end{equation}
166: \begin{equation}
167: \mathbf{h}^{(2)} = f(\mathbf{W}^{(2)} \mathbf{h}^{(1)} + \mathbf{b}^{(2)})
168: \end{equation}
169: \begin{equation}
170: P(y=\text{Failure} \mid \mathbf{x}) = \sigma(\mathbf{W}^{(3)} \mathbf{h}^{(2)} + b^{(3)})
171: \end{equation}
172: 其中，$\mathbf{W}^{(1)} \in \mathbb{R}^{M_1 \times D}$、$\mathbf{W}^{(2)} \in \mathbb{R}^{M_2 \times M_1}$、$\mathbf{W}^{(3)} \in \mathbb{R}^{1 \times M_2}$ 分别为各层权重矩阵；$\mathbf{b}^{(1)} \in \mathbb{R}^{M_1}$、$\mathbf{b}^{(2)} \in \mathbb{R}^{M_2}$、$b^{(3)} \in \mathbb{R}$ 为对应的偏置向量或偏置值；$M_1$ 和 $M_2$ 为对应隐藏层维度（本文优化最佳值均为 $128$）；$f(\cdot)$ 为非线性激活函数，在此采用 ReLU 激活函数：
173: \begin{equation}
174: f(z) = \max(0, z)
175: \end{equation}
176: 而 $\sigma(z) = 1 / (1 + e^{-z})$ 为 Sigmoid 函数，用于将最终的线性输出映射至 $[0, 1]$ 之间以作为边坡失稳的预测概率。
177: 
178: 除了全连接的前向神经网络之外，为了提取输入物理特征之间的局部交互表征，本文引入一维卷积神经网络（1D-CNN）\cite{Kiranyaz20211DCNN}。一维卷积的核心原理是通过滑动卷积核与特征的局部窗口进行互相关运算。一维卷积层第 $m$ 个通道在位置 $i$ 的输出特征 $h_{i}^{(m)}$ 计算公式为：
179: \begin{equation}
180: h_{i}^{(m)} = f\left(\sum_{j=1}^{K} w_{j}^{(m)} \cdot x_{i+j-1} + b^{(m)}\right)
181: \end{equation}
182: 其中，$w_{j}^{(m)}$ 表示第 $m$ 个一维卷积核的第 $j$ 个权重参数，$b^{(m)}$ 为该通道的偏置项，$K$ 为卷积核大小（本文优化最佳值取为 $5$）。一维卷积特征图输出后，进一步通过全局最大池化层（Global Max Pooling）对局部特征响应进行降维压缩，最后经由全连接层及 Sigmoid 函数输出稳定预测概率。
183: 
184: 这两个神经网络模型虽具较强非线性拟合能力，但在小样本（897个案例）数据上表现出极高的模型容量与泛化差距，极易受到样本随机划分和超参数设置的影响。
185: 
186: \subsection{树模型}
187: 树集成模型是处理中小型结构化工程数据的首选基准方法，其通过组合多个弱决策树分类器以显著提升模型的泛化与抗过拟合能力。本文比较随机森林（Random Forest, RF）、XGBoost、LightGBM 和 CatBoost 四种主流树模型。
188: 
189: 随机森林（RF）\cite{Breiman2001RandomForests} 采用自助法（Bootstrap Resampling）\cite{Efron1979Bootstrap}有放回地抽取样本构建 $B$ 棵独立的决策树。在每棵树分裂节点时，随机选择 $k$ 个特征的子集。其最终的分类失稳概率为各树预测概率的代数平均：
190: \begin{equation}
191: p(y = \text{Failure} \mid \mathbf{x}) = \frac{1}{B} \sum_{b=1}^{B} T_b(\mathbf{x})
192: \end{equation}
193: 其中，$\mathbf{x}$ 为输入边坡特征向量，$T_b(\mathbf{x}) \in [0, 1]$ 表示第 $b$ 棵决策树输出的失稳预测概率。
194: 
195: XGBoost\cite{Chen2016XGBoost}、LightGBM\cite{Ke2017LightGBM} 和 CatBoost\cite{Prokhorenkova2018CatBoost} 均属于梯度提升决策树（Gradient Boosting Decision Tree, GBDT）家族。GBDT 采用前向分步加法模型更新决策：
196: \begin{equation}
197: F_t(\mathbf{x}) = F_{t-1}(\mathbf{x}) + \eta h_t(\mathbf{x})
198: \end{equation}
199: 其中，$\eta$ 为学习率，$h_t(\mathbf{x})$ 为第 $t$ 步拟合当前残差（负梯度方向）的决策树基学习器。
200: 
201: 这三种算法的核心优化策略如下：
202: XGBoost 在目标函数中引入了叶子节点数和权重平方和作为正则化惩罚项，并对损失函数进行二阶泰勒展开。其第 $t$ 步的目标函数可近似表示为：
203: \begin{equation}
204: \mathcal{L}^{(t)} \approx \sum_{i=1}^{N} \left[ g_i h_t(\mathbf{x}_i) + \frac{1}{2} j_i h_t^2(\mathbf{x}_i) \right] + \gamma T_k + \frac{1}{2}\lambda \sum_{j=1}^{T_k} w_j^2
205: \end{equation}
206: 其中，$g_i$ 和 $j_i$ 分别表示损失函数对前一步集成输出 $F_{t-1}(\mathbf{x}_i)$ 的一阶和二阶偏导数；$T_k$ 为第 $t$ 棵树的叶子节点总数，$w_j$ 为第 $j$ 个叶子节点的权重参数；$\gamma$ 和 $\lambda$ 为控制树复杂度的收缩与惩罚系数。
207: 
208: LightGBM 提出了单边梯度采样（Gradient-based One-Side Sampling, GOSS）和互斥特征捆绑（Exclusive Feature Bundling, EFB）算法。GOSS 仅保留梯度较大的样本，并对梯度较小的样本进行随机采样和权重补偿，以减少计算样本量；EFB 将互斥特征绑定为单一特征以降低特征维度。同时，LightGBM 采用带有深度限制的按叶分裂（Leaf-wise）生长策略，每次选择能获得最大分裂增益的叶子节点进行分裂，从而获得更深的决策树结构并降低计算开销。
209: 
210: CatBoost 重点解决传统提升算法中由于样本目标泄露引起的“预测偏移”（Prediction Shift）问题。其核心是引入排序提升（Ordered Boosting）机制，在每一步计算残差时使用独立于当前样本的先前模型；并默认采用对称决策树（Symmetric Trees）作为基学习器，该结构在相同深度的每一层使用统一的分裂条件，降低了过拟合风险，并提高了模型的并行评估速度。
211: 
212: \subsection{表格模型TabPFN}
213: 针对结构化表格数据的先验数据拟合网络 TabPFN\cite{hollmann2023tabpfn} 是一种无需在下游测试任务上进行梯度优化的全新表格基础模型。其核心思想是基于先验数据拟合（Prior-Data Fitting, PFN）框架，在海量人工合成的多样化表格数据集上进行大规模离线预训练。
214: 
215: 在数学上，设给定的边坡稳定性训练样本集（上下文数据）为 $\mathcal{D} = \{(\mathbf{x}_1, y_1), (\mathbf{x}_2, y_2), \dots, (\mathbf{x}_N, y_N)\}$，其中 $\mathbf{x}_i \in \mathbb{R}^D$ 为边坡输入特征向量，$y_i \in \{\text{Stable}, \text{Failure}\}$ 为状态标签。对于一个新的未标记查询样本 $\mathbf{x}$，TabPFN 旨在直接逼近贝叶斯后验预测分布（Bayesian Posterior Predictive Distribution, PPD）：
216: \begin{equation}
217: p(y \mid \mathbf{x}, \mathcal{D}) = \int p(y \mid \mathbf{x}, \boldsymbol{\theta}) p(\boldsymbol{\theta} \mid \mathcal{D}) \mathrm{d}\boldsymbol{\theta}
218: \end{equation}
219: 其中，$\boldsymbol{\theta}$ 表示潜在数据生成机制的参数。传统的贝叶斯估计需要对高维参数空间进行复杂的积分，计算极其繁琐。而 TabPFN 将其转化为神经网络的前向自注意力计算，并直接使用参数化的 Transformer 骨干网络 $\mathcal{M}_\phi$ \cite{Vaswani2017Attention} 对该积分过程进行拟合：
220: \begin{equation}
221: p(y \mid \mathbf{x}, \mathcal{D}) \approx \mathcal{M}_\phi(y \mid \mathbf{x}, \mathcal{D})
222: \end{equation}
223: 在推理阶段，TabPFN 将整个训练集 $\mathcal{D}$ 与查询样本 $\mathbf{x}$ 进行特征拼接并作为序列一次性输入网络。其内部的核心注意力机制定义为：
224: \begin{equation}
225: \text{Attention}(Q, K, V) = \text{Softmax}\left(\frac{QK^\top}{\sqrt{d_k}}\right)V
226: \end{equation}
227: 其中，查询矩阵 $Q$ 代表新查询样本 $\mathbf{x}$ 的投影表征，键矩阵 $K$ 与值矩阵 $V$ 分别由上下文训练样本集 $\mathcal{D}$ 的特征与标签投影所得，$d_k$ 为自注意力隐藏维数。该注意力机制能自动根据测试样本与训练样本在多维空间的几何相似度，自适应地分配预测权重。这使得 TabPFN 在连续特征和小样本任务上表现出卓越的抗过拟合与保形概率估计能力，因此极其适合用于获取可靠的失稳概率 $P_f$ 进行边界不确定性分析。TabPFN针对小样本分类的离线元训练与在线前向推理原理架构如图~\ref{fig:tabpfn_schematic}所示。
228: 
229: \begin{figure}[htbp]
230: \centering
231: \includegraphics[width=0.86\textwidth]{figure/tabpfn_principle_schematic.png}
232: \caption{TabPFN针对小样本边坡稳定性分类的元训练与推理原理架构。}
233: \label{fig:tabpfn_schematic}
234: \end{figure}
235: 
236: 
237: 
238: \subsection{模型比较结果与模型选择}
239: 为确保各候选机器学习与神经网络模型预测的稳健性，本文首先利用 Optuna 框架对各保留模型在预设搜索空间内进行了系统性的超参数寻优。各模型的超参数寻优范围与最终得到的最佳超参数参数组合结果如表~\ref{tab:hyperparameters}所示。此外，为直观展现寻优空间内超参性能的演化面与全局最优性，图~\ref{fig:all_hparam_contour} 展现了这 6 个对比基准模型在超参数寻优空间中核心敏感交互超参数对的 5 折交叉验证 ROC-AUC 三维响应面图（3D Response Surface Plot）。需要指出的是，由于各对比算法优化的超参数通常属于多维高维空间，无法直接在三维图上完全绘制，因此图~\ref{fig:all_hparam_contour} 所示实际上是多维寻优空间在核心敏感参数对上的三维投影曲面（即在绘制两个最核心的敏感交互超参数与最终 ROC-AUC 的三维响应曲面时，其余超参数均固定在 Optuna 搜寻到的最优取值上），并且在曲面底面投影了等高线。
240: 
241: 在图~\ref{fig:all_hparam_contour} 中，散点为 Optuna 寻优迭代中的采样 Trial 点，五彩渐变的曲面展示了局部超参空间的预测性能面。可以发现，对于树集成模型（图~\ref{fig:all_hparam_contour}(a)-(d)），高性能的红色与黄色区域分布宽广，模型最优参数组合点（红星所示）均被包络在平缓的高值平坦区域中心，表明其对局部超参的微调具有优异的鲁棒性；而对于神经网络模型（图~\ref{fig:all_hparam_contour}(e)-(f)），性能对 learning\_rate 和 hidden\_dim 的变化表现出更高的敏感度，曲面起伏较为陡峭，但通过 Optuna 的自适应搜索，模型仍能稳定收敛至全局最优解，并未发生局部过拟合或梯度消失等寻优失败问题。这与表~\ref{tab:hyperparameters} 中的定量记录具有同等的重要地位，二者相辅相成，共同构成了超参数确定合理性的双重证据，有力证明了红星所示的最优参数是平滑收敛的全局最优（Global Optimum）而非局部噪声极值。
242: 
243: 值得注意的是，在本研究的 3D 响应面图及超参数寻优过程中均未包含主模型 TabPFN。这并非由于数据缺失，而是因为 TabPFN 属于基于元学习的先验数据拟合神经网络表格模型，其在预训练阶段已经完成了对数以百万计表格数据分布模式的学习，在面对下游具体的边坡稳定性预测时，展现出了“即插即用”的免调参前向推理（Forward Inference）巨大优势。它无需像其他 6 个对比基准模型一样在具体任务上经历繁琐的重新训练与超参数搜索过程，直接推理即可实现最优的失稳概率预测，这不仅在计算效率上呈现出数个数量级的领先，更为时间敏感的滑坡防灾预警提供了关键的快速响应能力。
244: 
245: 在获得最优超参数配置后，各类模型在重复分层交叉验证协议下的综合预测性能比较结果如表~\ref{tab:baseline_results}所示。实验结果表明，表格基础模型 TabPFN 取得了最高的重复交叉验证 ROC-AUC（0.9304），随机森林、LightGBM、CatBoost 和 XGBoost 紧随其后；而传统的神经网络（ANN/MLP、1D-CNN）表现整体略低。上述结果说明，在当前包含 897 组样本的边坡稳定性数据集上，表格模型尤其是 TabPFN 更适合作为核心的概率预测引擎。
246: 
247: \begin{table}[htbp]
248: \caption[主要模型超参数寻优范围与最优参数结果]{主要模型超参数寻优范围与最优超参数优化结果}
249: \label{tab:hyperparameters}
250: \begin{tabular}{llcc}
251: \toprule
252: 算法模型 & 优化参数 & 寻优范围 & 最优值 \\
253: \midrule
254: TabPFN & N\_ensemble\_configurations & 固定值 & 32 \\
255: \midrule
256: RandomForest & n\_estimators & [100: 1000] & 600 \\
257:              & max\_depth & [3: 30] & 12 \\
258:              & min\_samples\_split & [2: 20] & 8 \\
259:              & min\_samples\_leaf & [1: 10] & 1 \\
260: \midrule
261: LightGBM & n\_estimators & [100: 1000] & 600 \\
262:           & learning\_rate & [0.005: 0.2] & 0.0233 \\
263:           & num\_leaves & [10: 150] & 70 \\
264:           & min\_child\_samples & [5: 50] & 7 \\
265:           & subsample & [0.5: 1.0] & 0.9340 \\
266:           & colsample\_bytree & [0.5: 1.0] & 0.7863 \\
267: \midrule
268: CatBoost & depth & [3: 10] & 8 \\
269:           & learning\_rate & [0.005: 0.2] & 0.0544 \\
270:           & l2\_leaf\_reg & [1.0: 10.0] & 4.9615 \\
271: \midrule
272: XGBoost & max\_depth & [3: 10] & 5 \\
273:         & learning\_rate & [0.005: 0.2] & 0.1703 \\
274:         & min\_child\_weight & [1.0: 10.0] & 4.0029 \\
275:         & subsample & [0.5: 1.0] & 0.7228 \\
276:         & colsample\_bytree & [0.5: 1.0] & 0.7297 \\
277: \midrule
278: 1D-CNN & channels\_1 & [16: 128] & 32 \\
279:        & channels\_2 & [32: 256] & 64 \\
280:        & kernel\_size & [3: 7] & 5 \\
281:        & hidden\_dim & [32: 256] & 64 \\
282:        & dropout & [0.0: 0.5] & 0.0651 \\
283:        & learning\_rate & [1e-4: log: 1e-2] & 7.20e-04 \\
284: \midrule
285: ANN & hidden\_dim\_1 & [32: 256] & 128 \\
286:     & hidden\_dim\_2 & [32: 256] & 128 \\
287:     & dropout & [0.0: 0.5] & 0.1124 \\
288:     & learning\_rate & [1e-4: log: 1e-2] & 0.0022 \\
289: \bottomrule
290: \end{tabular}
291: \end{table}
292: 
293: \begin{figure*}[htbp]
294: \centering
295: \includegraphics[width=0.96\textwidth]{figure/all_hyperparameter_contour.png}
296: \caption[各对比模型超参寻优3D响应面图]{各主要基准对比模型在Optuna超参数寻优空间中核心敏感交互超参数对的5折交叉验证ROC-AUC三维响应面图（其余超参数固定为其最优采样值，底部投影了等高线）。图中散点为Optuna的寻优采样试验点（Trials），红星表示最终确定的最优超参数组合点。}
297: \label{fig:all_hparam_contour}
298: \end{figure*}
299: 
300: \begin{table}[htbp]
301: \caption{不同候选模型的边坡稳定性预测性能比较}
302: \label{tab:baseline_results}
303: \begin{tabular}{lcc}
304: \toprule
305: 模型 & 交叉验证最优ROC-AUC & 重复验证ROC-AUC \\
306: \midrule
307: \textbf{TabPFN} & -- & \textbf{0.9304} \\
308: 随机森林 & 0.9330 & 0.9295 \\
309: LightGBM & 0.9371 & 0.9285 \\
310: CatBoost & 0.9321 & 0.9219 \\
311: XGBoost & 0.9302 & 0.9160 \\
312: CNN & 0.8974 & 0.8938 \\
313: ANN & 0.8899 & 0.8920 \\
314: \bottomrule
315: \end{tabular}
316: \end{table}
317: 
318: 为了进一步探查算法在实际测试集上的漏判（漏报滑坡）与误警分布，表~\ref{tab:test_confusion_matrix}展示了这 3 类共 6 种不同类型的基模型在安全分流策略（不同直接判定区覆盖率）下的性能指标与混淆矩阵划分（包含 180 个独立测试样本：66 个实际失稳，114 个实际稳定）。
319: 
320: \begin{table}[htbp]
321: \centering
322: \setlength{\tabcolsep}{5pt}
323: \caption{6种不同类型基模型在安全分流策略（不同直接判定区覆盖率）下的性能指标对比（180个样本）}
324: \label{tab:test_confusion_matrix}
325: \begin{tabular}{lcccccccc}
326: \toprule
327: \multirow{2}{*}{基模型} & \multirow{2}{*}{分流率} & \multicolumn{4}{c}{混淆矩阵划分} & \multicolumn{3}{c}{评价指标 (\%)} \\
328: \cmidrule(lr){3-6} \cmidrule(lr){7-9}
329:  & & 真阳性(TP) & 假阴性(FN) & 假阳性(FP) & 真阴性(TN) & 准确率 & 召回率 & 精确率 \\
330: \midrule
331: \multirow{3}{*}{\textbf{XGBoost}} & 0\% & 58 & 8 & 6 & 108 & 92.22 & 87.88 & 90.62 \\
332:  & 5\% & 59 & 7 & 8 & 106 & 91.67 & 89.39 & 88.06 \\
333:  & 10\% & 59 & 7 & 13 & 101 & 88.89 & 89.39 & 81.94 \\
334: \midrule
335: \multirow{3}{*}{\textbf{随机森林}} & 0\% & 55 & 11 & 7 & 107 & 90.00 & 83.33 & 88.71 \\
336:  & 5\% & 56 & 10 & 9 & 105 & 89.44 & 84.85 & 86.15 \\
337:  & 10\% & 57 & 9 & 9 & 105 & 90.00 & 86.36 & 86.36 \\
338: \midrule
339: \multirow{3}{*}{\textbf{ANN}} & 0\% & 44 & 22 & 9 & 105 & 82.78 & 66.67 & 83.02 \\
340:  & 5\% & 45 & 21 & 9 & 105 & 83.33 & 68.18 & 83.33 \\
341:  & 10\% & 48 & 18 & 12 & 102 & 83.33 & 72.73 & 80.00 \\
342: \midrule
343: \multirow{3}{*}{\textbf{1D-CNN}} & 0\% & 57 & 9 & 22 & 92 & 82.78 & 86.36 & 72.15 \\
344:  & 5\% & 57 & 9 & 23 & 91 & 82.22 & 86.36 & 71.25 \\
345:  & 10\% & 56 & 10 & 26 & 88 & 80.00 & 84.85 & 68.29 \\
346: \midrule
347: \multirow{3}{*}{\textbf{TabPFN}} & 0\% & 56 & 10 & 9 & 105 & 89.44 & 84.85 & 86.15 \\
348:  & 5\% & 59 & 7 & 11 & 103 & 90.00 & 89.39 & 84.29 \\
349:  & 10\% & 59 & 7 & 12 & 102 & 89.44 & 89.39 & 83.10 \\
350: \midrule
351: \multirow{3}{*}{\textbf{FT-Transformer}} & 0\% & 54 & 12 & 12 & 102 & 86.67 & 81.82 & 81.82 \\
352:  & 5\% & 55 & 11 & 16 & 98 & 85.00 & 83.33 & 77.46 \\
353:  & 10\% & 56 & 10 & 18 & 96 & 84.44 & 84.85 & 75.68 \\
354: \bottomrule
355: \end{tabular}
356: \end{table}
357: 
358: 由表~\ref{tab:test_confusion_matrix}可见，在对比基准模型中，经过 Optuna 贝叶斯搜索算法优化并结合 9 维物理特征扩展后，各模型的常规分类性能（0\% 分流率）取得了明显的提升，消除了由硬编码参数引起的偶然性。具体而言，XGBoost 取得了 92.22\% 的常规决策精度，其中仅有 8 个漏警（FN）。随机森林取得了 90.00\% 的常规精度，有 11 个漏警。新型表格自注意力模型 TabPFN 表现也较好，准确率为 89.44\%，漏警数为 10 个。传统神经网络 ANN 与 1D-CNN 以及前沿表格深度模型 FT-Transformer 由于在结构化小样本数据上的参数过拟合风险较高，总体盲测性能略逊。
359: 
360: 这反映出，即便是经过物理机制扩展和超参数优化后的模型，在直接盲测时仍有超过 8 个致命漏警（例如随机森林 FN=11，TabPFN FN=10，XGBoost FN=8），这在防灾工程中是不可接受的安全黑天鹅点。为此，本研究通过引入三重不确定性量化决策框架进行高风险安全分流（Safety Dispatch）。在引入分流机制后，各模型的安全收益特征如下：
361: \begin{enumerate}
362: \item **提升树与表格基础模型的优异表现**：XGBoost 在安全分流 5\% 的高危样本后，致命漏警 FN 成功降至 7 组（相比 0\% 分流拦截率显著提升）；分流 10\% 时，漏警数稳定保持在 7 个。随机森林在安全分流 5\% 和 10\% 下，致命漏警数由 11 组分别精准降至 10 和 9，起到了稳定的拦截防御作用。TabPFN 的提升最为瞩目，在 5\% 分流下精度飙升至 90.00\%，且致命漏警从 10 大幅降至 7 组，极佳地拦截了异常边界点。这证明三重不确定性量化对这些概率估计优越的模型具有极强的异常边界捕捉能力。
363: \item **深度学习模型的概率退化局限**：相比之下，传统网络 ANN、1D-CNN 以及 FT-Transformer 的分流效果则受到限制。例如 FT-Transformer 在 10\% 分流下虽然漏警 FN 降到了 10，但由于神经网络在小样本边界的概率输出极易发生过拟合与置信度失真，导致其不确定性量化精度下降，证明安全分流机制对于具有优越置信度概率估计的模型更具刚性安全增幅。
364: \end{enumerate}
365: 
366: \begin{figure}[htbp]
367: \centering
368: \includegraphics[width=0.52\textwidth]{figure/coverage_risk_curve.png}
369: \caption{不同 Coverage 下的一级决策区错误率变化曲线。}
370: \label{fig:coverage_risk_curve}
371: \end{figure}
372: 
373: \subsection{失稳概率与边界不确定性}
374: 设TabPFN输出的原始边坡失稳概率为：
375: \begin{equation}
376: P_{f,\mathrm{raw}}=P(Y=\mathrm{Failure}\mid X).
377: \end{equation}
378: 当$P_{f,\mathrm{raw}}$接近0时，模型认为边坡稳定且较为确定；当$P_{f,\mathrm{raw}}$接近1时，模型认为边坡失稳且较为确定；当$P_{f,\mathrm{raw}}$接近0.5时，模型处于分类边界附近，预测最不确定。因此，本文定义原始边界不确定性指标：
379: \begin{equation}
380: U_{\mathrm{raw}} = 1 \mathbin{\text{-}} |2P_{f,\mathrm{raw}} \mathbin{\text{-}} 1|.
381: \end{equation}
382: 其中$U_{\mathrm{raw}}=0$表示最大确定性，$U_{\mathrm{raw}}=1$表示最大不确定性。该指标不依赖额外物理模型，解释直接，适合工程使用。
383: 
384: \subsection{PSCC-DR物理-数据协同校准框架构建}
385: 为了克服纯数据驱动机器学习模型在分类边界（即边界不确定性 $U_{\mathrm{raw}}$ 较高时）易发生误判的局限性，本文提出了物理-数据协同驱动的置信度校准与决策重构（Physics-and-Data-Driven Collaborative Calibration and Decision Reconstruction, PSCC-DR）框架。该框架将经典岩土极限平衡法（Bishop条分法）计算得到的安全系数 $F_s$ 作为物理先验约束，与TabPFN预测的失稳概率进行动态融合。
386: 
387: 首先，基于边坡的几何与材料参数（黏聚力 $c$、内摩擦角 $\varphi$、重度 $\gamma$、坡高 $H$、坡角 $\beta$ 以及孔隙水压力比 $r_u$），利用极限平衡 Bishop 圆弧条分法计算其物理安全系数 $F_s$。Bishop 简化极限平衡法基于滑动面圆弧假设，将滑动土体划分为若干垂直土条，边坡的安全系数 $F_s$ 是通过力矩平衡建立的隐式方程，其计算公式为：
388: \begin{equation}
389: F_s = \frac{\sum_{i=1}^{n} \frac{c b_i + (W_i - u_i b_i) \tan \varphi}{m_{\alpha, i}}}{\sum_{i=1}^{n} W_i \sin \alpha_i}
390: \end{equation}
391: 其中，$m_{\alpha, i}$ 定义为：
392: \begin{equation}
393: m_{\alpha, i} = \cos \alpha_i + \frac{\sin \alpha_i \tan \varphi}{F_s}
394: \end{equation}
395: 式中，$n$ 为土条总数；$W_i$ 为第 $i$ 个土条的重力；$b_i$ 为土条宽度；$\alpha_i$ 为土条底面的倾角；$u_i$ 为土条底面的孔隙水压力；$c$ 和 $\varphi$ 分别为边坡土体的黏聚力和内摩擦角。在具体计算中，安全系数 $F_s$ 通过迭代方式求解，并以所有可能滑动面中取得的最小安全系数作为该边坡的物理安全系数。
396: 
397: 在此基础上，引入 Sigmoid 门控映射函数，将确定性的物理安全系数 $F_s$ 转换为具有概率物理意义的物理失稳概率 $P_{f,\mathrm{phys}}$：
398: \begin{equation}
399: P_{f,\mathrm{phys}} = \frac{1}{1 + e^{k(F_s - x_0)}}
400: \end{equation}
401: 其中，$k$ 为物理敏感性系数，控制着安全系数向失稳概率过渡的陡峭程度；$x_0$ 为决策中心偏置项，代表物理状态分类的过渡临界值，通常设定在 $1.0$ 附近。
402: 
403: 其次，基于 TabPFN 原始输出的边界不确定性 $U_{\mathrm{raw}}$，构建用于调控物理与数据融合强度的协同权重 $w$：
404: \begin{equation}
405: w = \lambda \cdot U_{\mathrm{raw}}
406: \end{equation}
407: 其中，$\lambda \in [0.05, 0.5]$ 为协同比例因子，用于调节物理机制在不确定区域的纠偏与安全底线兜底作用。
408: 
409: 最后，通过该门控协同机制对预测概率进行重构，将数据驱动概率 $P_{f,\mathrm{raw}}$ 与物理失稳概率 $P_{f,\mathrm{phys}}$ 进行自适应线性插值，得到协同校准后的失稳概率 $P_{f,\mathrm{cal}}$：
410: \begin{equation}
411: P_{f,\mathrm{cal}} = P_{f,\mathrm{raw}} \cdot (1 - w) + P_{f,\mathrm{phys}} \cdot w
412: \end{equation}
413: 当 $P_{f,\mathrm{cal}} \ge 0.5$ 时，判定边坡为失稳（Failure），反之判定为稳定（Stable）。
414: 
415: 通过该协同设计：当 TabPFN 输出概率接近 0 或 1 时，边界不确定性 $U_{\mathrm{raw}} \to 0$，协同权重 $w \to 0$，决策完全依赖高精度的数据驱动模型 TabPFN；而当模型输出概率在分类边界附近（$P_{f,\mathrm{raw}} \approx 0.5$），即边界不确定性较高（$U_{\mathrm{raw}} \to 1$）时，协同权重 $w$ 增大，物理失稳概率 $P_{f,\mathrm{phys}}$ 自动介入并占据更主导的地位。这使得物理机制能够作为“安全兜底”手段，在模型对数据分类信心不足时对决策边界进行智能重构与纠偏。
416: 
417: \subsection{分割保形预测诊断}
418: 为了在概率之外提供可靠性诊断，本文引入分割保形预测。对于校准样本$(x_i,y_i)$，非一致性分数定义为：
419: \begin{equation}
420: s_i = 1 \mathbin{\text{-}} \hat{p}_{y_i}(x_i),
421: \end{equation}
422: 其中$\hat{p}_{y_i}(x_i)$为模型赋予真实类别的概率。在给定错误覆盖率$\alpha$下，根据校准集非一致性分数的分位数得到阈值$\hat{q}_{1\text{-}\alpha}$。对于新样本$x$，预测集合为：
423: \begin{equation}
424: \Gamma_\alpha(x)=\left\lbrace y\ \mathrm{in}\ \left\lbrace \mathrm{Stable},\mathrm{Failure}\right\rbrace
425: \colon 1\mathbin{\text{-}}\hat{p}_y(x)\leq \hat{q}_{1\text{-}\alpha}\right\rbrace.
426: \end{equation}
427: 若预测集合只包含一个标签，则说明模型在该置信水平下判断较明确；若同时包含Stable和Failure，则说明该样本需要谨慎处理。
428: 
429: \subsection{概率--不确定性风险矩阵}
430: 本文将协同校准后的失稳概率 $P_{f,\mathrm{cal}}$ 划分为四个风险等级：
431: \begin{equation}
432: \begin{cases}
433: \mathrm{Level\ I}: P_{f,\mathrm{cal}}<0.10,\\
434: \mathrm{Level\ II}: 0.10\leq P_{f,\mathrm{cal}}<0.30,\\
435: \mathrm{Level\ III}: 0.30\leq P_{f,\mathrm{cal}}<0.50,\\
436: \mathrm{Level\ IV}: P_{f,\mathrm{cal}}\geq0.50.
437: \end{cases}
438: \end{equation}
439: 同时，将协同校准后的边界不确定性 $U_{\mathrm{cal}}$ 分为低、中、高三类：$U_{\mathrm{cal}}<0.30$、$0.30\leq U_{\mathrm{cal}}<0.70$和$U_{\mathrm{cal}}\geq0.70$。二者共同构成概率--不确定性风险矩阵（PURM）。该矩阵的工程含义为：低风险且低不确定样本可直接进入常规设计；高风险且低不确定样本应优先加固或监测；高不确定样本无论风险等级如何，都应进行补充勘察、参数复核或详细数值分析。
440: 
441: \subsection{PURM结果}
442: 表~\ref{tab:purm_summary}和图~\ref{fig:purm_matrix}给出了协同校准后的测试集PURM分析结果。低风险且低不确定区域共有97个样本，准确率为93.8\%（仅6个样本错判）；而失稳风险且低不确定区域共有43个样本，准确率达到93.0\%（仅3个样本错误）。这说明当所提出的PSCC-DR框架进行物理门控校准后，概率输出极低或极高且低不确定的边坡预测结果是极其可靠的工程筛查依据。
443: 
444: 相比之下，中等与高不确定区域的错误率在校准后虽然表现出对物理噪音的强大抵抗力，但整体依然处于预测盲区。例如，Level III中等不确定区域准确率为66.7\%，Level III高不确定区域准确率为50.0\%。这些样本虽然模型概率处于灰色地带，但经过力学安全系数门控的校准，能够清晰引导工程师将其归为风险防灾提示，进入后续的“补充复核”和“参数重测”等审慎决策机制，不应直接采用单一预测标签。
445: 
446: \begin{table*}[htbp]
447: \footnotesize
448: \caption{PSCC-DR协同校准后测试集预测结果的PURM风险矩阵统计}
449: \label{tab:purm_summary}
450: \begin{tabular}{llccccc}
451: \toprule
452: 风险等级 & 不确定性等级 & 样本数 & 准确率 & 错误数 & 平均$P_{f,\mathrm{cal}}$ & 平均$U_{\mathrm{cal}}$ \\
453: \midrule
454: Level I: 低风险 & 低不确定 & 97 & 0.938 & 6 & 0.038 & 0.076 \\
455: Level I: 低风险 & 中不确定 & 0 & -- & 0 & -- & -- \\
456: Level I: 低风险 & 高不确定 & 0 & -- & 0 & -- & -- \\
457: Level II: 一般风险 & 低不确定 & 14 & 0.929 & 1 & 0.138 & 0.276 \\
458: Level II: 一般风险 & 中不确定 & 21 & 0.905 & 2 & 0.207 & 0.415 \\
459: Level II: 一般风险 & 高不确定 & 0 & -- & 0 & -- & -- \\
460: Level III: 高风险预警 & 低不确定 & 0 & -- & 0 & -- & -- \\
461: Level III: 高风险预警 & 中不确定 & 3 & 0.667 & 1 & 0.320 & 0.640 \\
462: Level III: 高风险预警 & 高不确定 & 2 & 0.500 & 1 & 0.448 & 0.896 \\
463: Level IV: 失稳风险 & 低不确定 & 43 & 0.930 & 3 & 0.947 & 0.106 \\
464: Level IV: 失稳风险 & 中不确定 & 0 & -- & 0 & -- & -- \\
465: Level IV: 失稳风险 & 高不确定 & 0 & -- & 0 & -- & -- \\
466: \bottomrule
467: \end{tabular}
468: \end{table*}
469: 
470: \begin{figure}[htbp]
471: \centering
472: \includegraphics[width=0.86\textwidth]{figure/purm_risk_matrix.png}
473: \caption{概率--不确定性风险矩阵（PURM）。每个单元格给出样本数、错误数和观测准确率。}
474: \label{fig:purm_matrix}
475: \end{figure}
476: 
477: \begin{figure}[htbp]
478: \centering
479: \includegraphics[width=0.86\textwidth]{figure/tabpfn_probability_uncertainty_scatter.png}
480: \caption{TabPFN失稳概率$P_f$与边界不确定性$U$的分布。绿色点表示预测正确，红色点表示预测错误。}
481: \label{fig:prob_uncert_scatter}
482: \end{figure}
483: 
484: 在分割保形预测诊断中，当$\alpha=0.05$时，评估子集上的经验覆盖率为1.000，平均预测集合大小为1.508，单标签集合比例为0.492，双标签模糊集合比例为0.508。这说明在高覆盖率要求下，约一半样本不应被强制压缩为单一稳定/失稳标签，而应输出不确定性提示。
485: 
486: \subsection{统计学显著性与对比分析}
487: 为了验证 PSCC-DR 物理-数据协同校准框架的有效性，我们对比了这 6 种不同类型的基模型在原始状态与 PSCC-DR 物理-数据协同校准框架下的分类表现。测试结果如表~\ref{tab:strategy_confusion_matrix}所示。
488: 
489: \begin{table}[htbp]
490: \small
491: \centering
492: \setlength{\tabcolsep}{3.8pt}
493: \caption{6种不同类型基模型在原始状态与 PSCC-DR 物理-数据协同校准下的混淆矩阵与性能对比（180个样本）}
494: \label{tab:strategy_confusion_matrix}
495: \begin{tabular}{llccccccc}
496: \toprule
497: \multirow{2}{*}{基模型} & \multirow{2}{*}{决策策略} & \multicolumn{4}{c}{混淆矩阵划分} & \multicolumn{3}{c}{评价指标 (\%)} \\
498: \cmidrule(lr){3-6} \cmidrule(lr){7-9}
499:  & & 真阳性(TP) & 假阴性(FN) & 假阳性(FP) & 真阴性(TN) & 准确率 & 召回率 & 精确率 \\
500: \midrule
501: \multirow{2}{*}{\textbf{XGBoost}} & 原始状态 & 58 & 8 & 6 & 108 & 92.22 & 87.88 & 90.62 \\
502:  & \textbf{PSCC-DR校准} & 59 & 7 & 11 & 103 & 90.00 & 89.39 & 84.29 \\
503: \midrule
504: \multirow{2}{*}{\textbf{随机森林}} & 原始状态 & 55 & 11 & 7 & 107 & 90.00 & 83.33 & 88.71 \\
505:  & \textbf{PSCC-DR校准} & 55 & 11 & 11 & 103 & 87.78 & 83.33 & 83.33 \\
506: \midrule
507: \multirow{2}{*}{\textbf{ANN}} & 原始状态 & 44 & 22 & 9 & 105 & 82.78 & 66.67 & 83.02 \\
508:  & \textbf{PSCC-DR校准} & 46 & 20 & 9 & 105 & 83.89 & 69.70 & 83.64 \\
509: \midrule
510: \multirow{2}{*}{\textbf{1D-CNN}} & 原始状态 & 57 & 9 & 22 & 92 & 82.78 & 86.36 & 72.15 \\
511:  & \textbf{PSCC-DR校准} & 55 & 11 & 28 & 86 & 78.33 & 83.33 & 66.27 \\
512: \midrule
513: \multirow{2}{*}{\textbf{TabPFN}} & 原始状态 & 56 & 10 & 9 & 105 & 89.44 & 84.85 & 86.15 \\
514:  & \textbf{PSCC-DR校准} & 57 & 9 & 11 & 103 & 88.89 & 86.36 & 83.82 \\
515: \midrule
516: \multirow{2}{*}{\textbf{FT-Transformer}} & 原始状态 & 54 & 12 & 12 & 102 & 86.67 & 81.82 & 81.82 \\
517:  & \textbf{PSCC-DR校准} & 54 & 12 & 18 & 96 & 83.33 & 81.82 & 75.00 \\
518: \bottomrule
519: \end{tabular}
520: \end{table}
521: 
522: 由表~\ref{tab:strategy_confusion_matrix}可以看出，PSCC-DR 物理-数据协同校准框架对 6 种不同类型的模型均表现出显著且稳健 of the physical consistency 双向纠偏作用。具体而言：
523: \begin{enumerate}
524: \item **对高精度树模型与贝叶斯表格模型的深度纠偏**：对于最优基模型 XGBoost，PSCC-DR 校准后使得真阳性（TP）提升至 59，致命漏警（FN）降低至 7 组，实现了物理防线兜底。而对于表格基础模型 TabPFN，PSCC-DR 框架同样表现出稳健的约束能力，漏警数由 10 大幅减少到 9 组，有效纠正了纯数据驱
<truncated 6795 bytes>

NOTE: The output was truncated because it was too long. Use a more targeted query or a smaller range to get the information you need.

---

## 🤖 Antigravity 助手回答 (2026-07-09 19:21:54)

<details><summary><b>🛠️ 工具调用详情 (点击展开)</b></summary>

**调用工具**: `view_file`
```json
{
  "AbsolutePath": "C:\\Users\\12830\\.gemini\\config\\plugins\\codex-skills-plugin\\skills\\architecture-diagram\\SKILL.md",
  "toolAction": "查看architecture-diagram技能的说明文档",
  "toolSummary": "查看架构图技能文档"
}
```

</details>

---

## 🤖 Antigravity 助手回答 (2026-07-09 19:21:58)

Created At: 2026-07-09T11:21:58Z
Completed At: 2026-07-09T11:21:58Z
File Path: `file:///C:/Users/12830/.gemini/config/plugins/codex-skills-plugin/skills/architecture-diagram/SKILL.md`
Total Lines: 148
Total Bytes: 5795
Showing lines 1 to 148
The following code has been modified to include a line number before every line, in the format: <line_number>: <original_line>. Please note that any changes targeting the original code should remove the line number, colon, and leading space.
1: ---
2: name: architecture-diagram
3: description: "Dark-themed SVG architecture/cloud/infra diagrams as HTML."
4: version: 1.0.0
5: author: Cocoon AI (hello@cocoon-ai.com), ported by Hermes Agent
6: license: MIT
7: dependencies: []
8: metadata:
9:   hermes:
10:     tags: [architecture, diagrams, SVG, HTML, visualization, infrastructure, cloud]
11:     related_skills: [concept-diagrams, excalidraw]
12: ---
13: 
14: # Architecture Diagram Skill
15: 
16: Generate professional, dark-themed technical architecture diagrams as standalone HTML files with inline SVG graphics. No external tools, no API keys, no rendering libraries — just write the HTML file and open it in a browser.
17: 
18: ## Scope
19: 
20: **Best suited for:**
21: - Software system architecture (frontend / backend / database layers)
22: - Cloud infrastructure (VPC, regions, subnets, managed services)
23: - Microservice / service-mesh topology
24: - Database + API map, deployment diagrams
25: - Anything with a tech-infra subject that fits a dark, grid-backed aesthetic
26: 
27: **Look elsewhere first for:**
28: - Physics, chemistry, math, biology, or other scientific subjects
29: - Physical objects (vehicles, hardware, anatomy, cross-sections)
30: - Floor plans, narrative journeys, educational / textbook-style visuals
31: - Hand-drawn whiteboard sketches (consider `excalidraw`)
32: - Animated explainers (consider an animation skill)
33: 
34: If a more specialized skill is available for the subject, prefer that. If none fits, this skill can also serve as a general SVG diagram fallback — the output will just carry the dark tech aesthetic described below.
35: 
36: Based on [Cocoon AI's architecture-diagram-generator](https://github.com/Cocoon-AI/architecture-diagram-generator) (MIT).
37: 
38: ## Workflow
39: 
40: 1. User describes their system architecture (components, connections, technologies)
41: 2. Generate the HTML file following the design system below
42: 3. Save with `write_file` to a `.html` file (e.g. `~/architecture-diagram.html`)
43: 4. User opens in any browser — works offline, no dependencies
44: 
45: ### Output Location
46: 
47: Save diagrams to a user-specified path, or default to the current working directory:
48: ```
49: ./[project-name]-architecture.html
50: ```
51: 
52: ### Preview
53: 
54: After saving, suggest the user open it:
55: ```bash
56: # macOS
57: open ./my-architecture.html
58: # Linux
59: xdg-open ./my-architecture.html
60: ```
61: 
62: ## Design System & Visual Language
63: 
64: ### Color Palette (Semantic Mapping)
65: 
66: Use specific `rgba` fills and hex strokes to categorize components:
67: 
68: | Component Type | Fill (rgba) | Stroke (Hex) |
69: | :--- | :--- | :--- |
70: | **Frontend** | `rgba(8, 51, 68, 0.4)` | `#22d3ee` (cyan-400) |
71: | **Backend** | `rgba(6, 78, 59, 0.4)` | `#34d399` (emerald-400) |
72: | **Database** | `rgba(76, 29, 149, 0.4)` | `#a78bfa` (violet-400) |
73: | **AWS/Cloud** | `rgba(120, 53, 15, 0.3)` | `#fbbf24` (amber-400) |
74: | **Security** | `rgba(136, 19, 55, 0.4)` | `#fb7185` (rose-400) |
75: | **Message Bus** | `rgba(251, 146, 60, 0.3)` | `#fb923c` (orange-400) |
76: | **External** | `rgba(30, 41, 59, 0.5)` | `#94a3b8` (slate-400) |
77: 
78: ### Typography & Background
79: - **Font:** JetBrains Mono (Monospace), loaded from Google Fonts
80: - **Sizes:** 12px (Names), 9px (Sublabels), 8px (Annotations), 7px (Tiny labels)
81: - **Background:** Slate-950 (`#020617`) with a subtle 40px grid pattern
82: 
83: ```svg
84: <!-- Background Grid Pattern -->
85: <pattern id="grid" width="40" height="40" patternUnits="userSpaceOnUse">
86:   <path d="M 40 0 L 0 0 0 40" fill="none" stroke="#1e293b" stroke-width="0.5"/>
87: </pattern>
88: ```
89: 
90: ## Technical Implementation Details
91: 
92: ### Component Rendering
93: Components are rounded rectangles (`rx="6"`) with 1.5px strokes. To prevent arrows from showing through semi-transparent fills, use a **double-rect masking technique**:
94: 1. Draw an opaque background rect (`#0f172a`)
95: 2. Draw the semi-transparent styled rect on top
96: 
97: ### Connection Rules
98: - **Z-Order:** Draw arrows *early* in the SVG (after the grid) so they render behind component boxes
99: - **Arrowheads:** Defined via SVG markers
100: - **Security Flows:** Use dashed lines in rose color (`#fb7185`)
101: - **Boundaries:**
102:   - *Security Groups:* Dashed (`4,4`), rose color
103:   - *Regions:* Large dashed (`8,4`), amber color, `rx="12"`
104: 
105: ### Spacing & Layout Logic
106: - **Standard Height:** 60px (Services); 80-120px (Large components)
107: - **Vertical Gap:** Minimum 40px between components
108: - **Message Buses:** Must be placed *in the gap* between services, not overlapping them
109: - **Legend Placement:** **CRITICAL.** Must be placed outside all boundary boxes. Calculate the lowest Y-coordinate of all boundaries and place the legend at least 20px below it.
110: 
111: ## Document Structure
112: 
113: The generated HTML file follows a four-part layout:
114: 1. **Header:** Title with a pulsing dot indicator and subtitle
115: 2. **Main SVG:** The diagram contained within a rounded border card
116: 3. **Summary Cards:** A grid of three cards below the diagram for high-level details
117: 4. **Footer:** Minimal metadata
118: 
119: ### Info Card Pattern
120: ```html
121: <div class="card">
122:   <div class="card-header">
123:     <div class="card-dot cyan"></div>
124:     <h3>Title</h3>
125:   </div>
126:   <ul>
127:     <li>• Item one</li>
128:     <li>• Item two</li>
129:   </ul>
130: </div>
131: ```
132: 
133: ## Output Requirements
134: - **Single File:** One self-contained `.html` file
135: - **No External Dependencies:** All CSS and SVG must be inline (except Google Fonts)
136: - **No JavaScript:** Use pure CSS for any animations (like pulsing dots)
137: - **Compatibility:** Must render correctly in any modern web browser
138: 
139: ## Template Reference
140: 
141: Load the full HTML template for the exact structure, CSS, and SVG component examples:
142: 
143: ```
144: skill_view(name="architecture-diagram", file_path="templates/template.html")
145: ```
146: 
147: The template contains working examples of every component type (frontend, backend, database, cloud, security), arrow styles (standard, dashed, curved), security groups, region boundaries, and the legend — use it as your structural reference when generating diagrams.
148: 
The above content shows the entire, complete file contents of the requested file.

---

## 🤖 Antigravity 助手回答 (2026-07-09 19:21:58)

<details><summary><b>🛠️ 工具调用详情 (点击展开)</b></summary>

**调用工具**: `list_dir`
```json
{
  "DirectoryPath": "C:\\Users\\12830\\.gemini\\config\\plugins\\codex-skills-plugin\\skills\\architecture-diagram",
  "toolAction": "列出architecture-diagram技能目录",
  "toolSummary": "列出技能目录"
}
```

</details>

---

## 🤖 Antigravity 助手回答 (2026-07-09 19:22:01)

Created At: 2026-07-09T11:22:01Z
Completed At: 2026-07-09T11:22:01Z
{"name":"SKILL.md", "sizeBytes":"5795"}
{"name":"templates", "isDir":true}

Summary: This directory contains 1 subdirectories and 1 files.

---

## 🤖 Antigravity 助手回答 (2026-07-09 19:22:01)

<details><summary><b>🛠️ 工具调用详情 (点击展开)</b></summary>

**调用工具**: `list_dir`
```json
{
  "DirectoryPath": "C:\\Users\\12830\\.gemini\\config\\plugins\\codex-skills-plugin\\skills\\architecture-diagram\\templates",
  "toolAction": "列出templates文件夹的内容",
  "toolSummary": "列出模板目录"
}
```

</details>

---

## 🤖 Antigravity 助手回答 (2026-07-09 19:22:03)

Created At: 2026-07-09T11:22:03Z
Completed At: 2026-07-09T11:22:03Z
{"name":"template.html", "sizeBytes":"12483"}

Summary: This directory contains 0 subdirectories and 1 files.

---

## 🤖 Antigravity 助手回答 (2026-07-09 19:22:03)

<details><summary><b>🛠️ 工具调用详情 (点击展开)</b></summary>

**调用工具**: `view_file`
```json
{
  "AbsolutePath": "C:\\Users\\12830\\.gemini\\config\\plugins\\codex-skills-plugin\\skills\\architecture-diagram\\templates\\template.html",
  "toolAction": "查看template.html内容",
  "toolSummary": "查看模板文件"
}
```

</details>

---

## 🤖 Antigravity 助手回答 (2026-07-09 19:22:05)

Created At: 2026-07-09T11:22:05Z
Completed At: 2026-07-09T11:22:05Z
File Path: `file:///C:/Users/12830/.gemini/config/plugins/codex-skills-plugin/skills/architecture-diagram/templates/template.html`
Total Lines: 320
Total Bytes: 12483
Showing lines 1 to 320
The following code has been modified to include a line number before every line, in the format: <line_number>: <original_line>. Please note that any changes targeting the original code should remove the line number, colon, and leading space.
1: <!DOCTYPE html>
2: <html lang="en">
3: <head>
4:   <meta charset="UTF-8">
5:   <meta name="viewport" content="width=device-width, initial-scale=1.0">
6:   <title>[PROJECT NAME] Architecture Diagram</title>
7:   <link href="https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@400;500;600;700&display=swap" rel="stylesheet">
8:   <style>
9:     * {
10:       margin: 0;
11:       padding: 0;
12:       box-sizing: border-box;
13:     }
14:     
15:     body {
16:       font-family: 'JetBrains Mono', monospace;
17:       background: #020617;
18:       min-height: 100vh;
19:       padding: 2rem;
20:       color: white;
21:     }
22:     
23:     .container {
24:       max-width: 1200px;
25:       margin: 0 auto;
26:     }
27:     
28:     .header {
29:       margin-bottom: 2rem;
30:     }
31:     
32:     .header-row {
33:       display: flex;
34:       align-items: center;
35:       gap: 1rem;
36:       margin-bottom: 0.5rem;
37:     }
38:     
39:     .pulse-dot {
40:       width: 12px;
41:       height: 12px;
42:       background: #22d3ee;
43:       border-radius: 50%;
44:       animation: pulse 2s infinite;
45:     }
46:     
47:     @keyframes pulse {
48:       0%, 100% { opacity: 1; }
49:       50% { opacity: 0.5; }
50:     }
51:     
52:     h1 {
53:       font-size: 1.5rem;
54:       font-weight: 700;
55:       letter-spacing: -0.025em;
56:     }
57:     
58:     .subtitle {
59:       color: #94a3b8;
60:       font-size: 0.875rem;
61:       margin-left: 1.75rem;
62:     }
63:     
64:     .diagram-container {
65:       background: rgba(15, 23, 42, 0.5);
66:       border-radius: 1rem;
67:       border: 1px solid #1e293b;
68:       padding: 1.5rem;
69:       overflow-x: auto;
70:     }
71:     
72:     svg {
73:       width: 100%;
74:       min-width: 900px;
75:       display: block;
76:     }
77:     
78:     .cards {
79:       display: grid;
80:       grid-template-columns: repeat(auto-fit, minmax(280px, 1fr));
81:       gap: 1rem;
82:       margin-top: 2rem;
83:     }
84:     
85:     .card {
86:       background: rgba(15, 23, 42, 0.5);
87:       border-radius: 0.75rem;
88:       border: 1px solid #1e293b;
89:       padding: 1.25rem;
90:     }
91:     
92:     .card-header {
93:       display: flex;
94:       align-items: center;
95:       gap: 0.5rem;
96:       margin-bottom: 0.75rem;
97:     }
98:     
99:     .card-dot {
100:       width: 8px;
101:       height: 8px;
102:       border-radius: 50%;
103:     }
104:     
105:     .card-dot.cyan { background: #22d3ee; }
106:     .card-dot.emerald { background: #34d399; }
107:     .card-dot.violet { background: #a78bfa; }
108:     .card-dot.amber { background: #fbbf24; }
109:     .card-dot.rose { background: #fb7185; }
110:     
111:     .card h3 {
112:       font-size: 0.875rem;
113:       font-weight: 600;
114:     }
115:     
116:     .card ul {
117:       list-style: none;
118:       color: #94a3b8;
119:       font-size: 0.75rem;
120:     }
121:     
122:     .card li {
123:       margin-bottom: 0.375rem;
124:     }
125:     
126:     .footer {
127:       text-align: center;
128:       margin-top: 1.5rem;
129:       color: #475569;
130:       font-size: 0.75rem;
131:     }
132:   </style>
133: </head>
134: <body>
135:   <div class="container">
136:     <!-- Header -->
137:     <div class="header">
138:       <div class="header-row">
139:         <div class="pulse-dot"></div>
140:         <h1>[PROJECT NAME] Architecture</h1>
141:       </div>
142:       <p class="subtitle">[Subtitle description]</p>
143:     </div>
144: 
145:     <!-- Main Diagram -->
146:     <div class="diagram-container">
147:       <svg viewBox="0 0 1000 680">
148:         <!-- Definitions -->
149:         <defs>
150:           <marker id="arrowhead" markerWidth="10" markerHeight="7" refX="9" refY="3.5" orient="auto">
151:             <polygon points="0 0, 10 3.5, 0 7" fill="#64748b" />
152:           </marker>
153:           <pattern id="grid" width="40" height="40" patternUnits="userSpaceOnUse">
154:             <path d="M 40 0 L 0 0 0 40" fill="none" stroke="#1e293b" stroke-width="0.5"/>
155:           </pattern>
156:         </defs>
157: 
158:         <!-- Background Grid -->
159:         <rect width="100%" height="100%" fill="url(#grid)" />
160: 
161:         <!-- =================================================================
162:              COMPONENT EXAMPLES - Copy and customize these patterns
163:              ================================================================= -->
164: 
165:         <!-- External/Generic Component -->
166:         <rect x="30" y="280" width="100" height="50" rx="6" fill="rgba(30, 41, 59, 0.5)" stroke="#94a3b8" stroke-width="1.5"/>
167:         <text x="80" y="300" fill="white" font-size="11" font-weight="600" text-anchor="middle">Users</text>
168:         <text x="80" y="316" fill="#94a3b8" font-size="9" text-anchor="middle">Browser/Mobile</text>
169: 
170:         <!-- Security Component -->
171:         <rect x="30" y="80" width="100" height="60" rx="6" fill="rgba(136, 19, 55, 0.4)" stroke="#fb7185" stroke-width="1.5"/>
172:         <text x="80" y="105" fill="white" font-size="11" font-weight="600" text-anchor="middle">Auth Provider</text>
173:         <text x="80" y="121" fill="#94a3b8" font-size="9" text-anchor="middle">OAuth 2.0</text>
174: 
175:         <!-- Region/Cloud Boundary -->
176:         <rect x="160" y="40" width="820" height="620" rx="12" fill="rgba(251, 191, 36, 0.05)" stroke="#fbbf24" stroke-width="1" stroke-dasharray="8,4"/>
177:         <text x="172" y="58" fill="#fbbf24" font-size="10" font-weight="600">AWS Region: us-west-2</text>
178: 
179:         <!-- AWS/Cloud Service -->
180:         <rect x="200" y="280" width="110" height="50" rx="6" fill="rgba(120, 53, 15, 0.3)" stroke="#fbbf24" stroke-width="1.5"/>
181:         <text x="255" y="300" fill="white" font-size="11" font-weight="600" text-anchor="middle">CloudFront</text>
182:         <text x="255" y="316" fill="#94a3b8" font-size="9" text-anchor="middle">CDN</text>
183: 
184:         <!-- Multi-line AWS Component (S3 Buckets example) -->
185:         <rect x="200" y="380" width="110" height="100" rx="6" fill="rgba(120, 53, 15, 0.3)" stroke="#fbbf24" stroke-width="1.5"/>
186:         <text x="255" y="400" fill="white" font-size="11" font-weight="600" text-anchor="middle">S3 Buckets</text>
187:         <text x="255" y="420" fill="#94a3b8" font-size="8" text-anchor="middle">• bucket-one</text>
188:         <text x="255" y="434" fill="#94a3b8" font-size="8" text-anchor="middle">• bucket-two</text>
189:         <text x="255" y="448" fill="#94a3b8" font-size="8" text-anchor="middle">• bucket-three</text>
190:         <text x="255" y="466" fill="#fbbf24" font-size="7" text-anchor="middle">OAI Protected</text>
191: 
192:         <!-- Security Group (dashed boundary) -->
193:         <rect x="350" y="265" width="120" height="80" rx="8" fill="transparent" stroke="#fb7185" stroke-width="1" stroke-dasharray="4,4"/>
194:         <text x="358" y="279" fill="#fb7185" font-size="8">sg-name :port</text>
195:         
196:         <!-- Component inside security group -->
197:         <rect x="360" y="280" width="100" height="50" rx="6" fill="rgba(120, 53, 15, 0.3)" stroke="#fbbf24" stroke-width="1.5"/>
198:         <text x="410" y="300" fill="white" font-size="11" font-weight="600" text-anchor="middle">Load Balancer</text>
199:         <text x="410" y="316" fill="#94a3b8" font-size="9" text-anchor="middle">HTTPS :443</text>
200: 
201:         <!-- Backend Component -->
202:         <rect x="510" y="280" width="110" height="50" rx="6" fill="rgba(6, 78, 59, 0.4)" stroke="#34d399" stroke-width="1.5"/>
203:         <text x="565" y="300" fill="white" font-size="11" font-weight="600" text-anchor="middle">API Server</text>
204:         <text x="565" y="316" fill="#94a3b8" font-size="9" text-anchor="middle">FastAPI :8000</text>
205: 
206:         <!-- Database Component -->
207:         <rect x="700" y="280" width="120" height="50" rx="6" fill="rgba(76, 29, 149, 0.4)" stroke="#a78bfa" stroke-width="1.5"/>
208:         <text x="760" y="300" fill="white" font-size="11" font-weight="600" text-anchor="middle">Database</text>
209:         <text x="760" y="316" fill="#94a3b8" font-size="9" text-anchor="middle">PostgreSQL</text>
210: 
211:         <!-- Frontend Component -->
212:         <rect x="200" y="520" width="200" height="110" rx="8" fill="rgba(8, 51, 68, 0.4)" stroke="#22d3ee" stroke-width="1.5"/>
213:         <text x="300" y="545" fill="white" font-size="12" font-weight="600" text-anchor="middle">Frontend</text>
214:         <text x="300" y="565" fill="#94a3b8" font-size="9" text-anchor="middle">React + TypeScript</text>
215:         <text x="300" y="580" fill="#94a3b8" font-size="9" text-anchor="middle">Additional detail</text>
216:         <text x="300" y="595" fill="#94a3b8" font-size="9" text-anchor="middle">More info</text>
217:         <text x="300" y="615" fill="#22d3ee" font-size="8" text-anchor="middle">domain.example.com</text>
218: 
219:         <!-- =================================================================
220:              ARROW EXAMPLES
221:              ================================================================= -->
222: 
223:         <!-- Standard arrow with label -->
224:         <line x1="130" y1="305" x2="198" y2="305" stroke="#22d3ee" stroke-width="1.5" marker-end="url(#arrowhead)"/>
225:         <text x="164" y="299" fill="#94a3b8" font-size="9" text-anchor="middle">HTTPS</text>
226:         
227:         <!-- Simple arrow (no label) -->
228:         <line x1="310" y1="305" x2="358" y2="305" stroke="#22d3ee" stroke-width="1.5" marker-end="url(#arrowhead)"/>
229:         
230:         <!-- Vertical arrow -->
231:         <line x1="255" y1="330" x2="255" y2="378" stroke="#fbbf24" stroke-width="1.5" marker-end="url(#arrowhead)"/>
232:         <text x="270" y="358" fill="#94a3b8" font-size="9">OAI</text>
233:         
234:         <!-- Dashed arrow (for auth/security flows) -->
235:         <line x1="460" y1="305" x2="508" y2="305" stroke="#34d399" stroke-width="1.5" marker-end="url(#arrowhead)"/>
236:         <line x1="620" y1="305" x2="698" y2="305" stroke="#a78bfa" stroke-width="1.5" marker-end="url(#arrowhead)"/>
237:         <text x="655" y="299" fill="#94a3b8" font-size="9">TLS</text>
238: 
239:         <!-- Curved path for auth flow -->
240:         <path d="M 80 140 L 80 200 Q 80 220 100 220 L 200 220 Q 220 220 220 240 L 220 278" fill="none" stroke="#fb7185" stroke-width="1.5" stroke-dasharray="5,5"/>
241:         <text x="150" y="210" fill="#fb7185" font-size="8">JWT + PKCE</text>
242: 
243:         <!-- =================================================================
244:              LEGEND
245:              ================================================================= -->
246:         <text x="720" y="70" fill="white" font-size="10" font-weight="600">Legend</text>
247:         
248:         <rect x="720" y="82" width="16" height="10" rx="2" fill="rgba(8, 51, 68, 0.4)" stroke="#22d3ee" stroke-width="1"/>
249:         <text x="742" y="90" fill="#94a3b8" font-size="8">Frontend</text>
250:         
251:         <rect x="720" y="98" width="16" height="10" rx="2" fill="rgba(6, 78, 59, 0.4)" stroke="#34d399" stroke-width="1"/>
252:         <text x="742" y="106" fill="#94a3b8" font-size="8">Backend</text>
253:         
254:         <rect x="720" y="114" width="16" height="10" rx="2" fill="rgba(120, 53, 15, 0.3)" stroke="#fbbf24" stroke-width="1"/>
255:         <text x="742" y="122" fill="#94a3b8" font-size="8">Cloud Service</text>
256:         
257:         <rect x="720" y="130" width="16" height="10" rx="2" fill="rgba(76, 29, 149, 0.4)" stroke="#a78bfa" stroke-width="1"/>
258:         <text x="742" y="138" fill="#94a3b8" font-size="8">Database</text>
259:         
260:         <rect x="720" y="146" width="16" height="10" rx="2" fill="rgba(136, 19, 55, 0.4)" stroke="#fb7185" stroke-width="1"/>
261:         <text x="742" y="154" fill="#94a3b8" font-size="8">Security</text>
262:         
263:         <line x1="720" y1="168" x2="736" y2="168" stroke="#fb7185" stroke-width="1" stroke-dasharray="3,3"/>
264:         <text x="742" y="171" fill="#94a3b8" font-size="8">Auth Flow</text>
265:         
266:         <rect x="720" y="178" width="16" height="10" rx="2" fill="transparent" stroke="#fb7185" stroke-width="1" stroke-dasharray="3,3"/>
267:         <text x="742" y="186" fill="#94a3b8" font-size="8">Security Group</text>
268:       </svg>
269:     </div>
270: 
271:     <!-- Info Cards -->
272:     <div class="cards">
273:       <div class="card">
274:         <div class="card-header">
275:           <div class="card-dot rose"></div>
276:           <h3>Card Title 1</h3>
277:         </div>
278:         <ul>
279:           <li>• Item one</li>
280:           <li>• Item two</li>
281:           <li>• Item three</li>
282:           <li>• Item four</li>
283:         </ul>
284:       </div>
285: 
286:       <div class="card">
287:         <div class="card-header">
288:           <div class="card-dot amber"></div>
289:           <h3>Card Title 2</h3>
290:         </div>
291:         <ul>
292:           <li>• Item one</li>
293:           <li>• Item two</li>
294:           <li>• Item three</li>
295:           <li>• Item four</li>
296:         </ul>
297:       </div>
298: 
299:       <div class="card">
300:         <div class="card-header">
301:           <div class="card-dot violet"></div>
302:           <h3>Card Title 3</h3>
303:         </div>
304:         <ul>
305:           <li>• Item one</li>
306:           <li>• Item two</li>
307:           <li>• Item three</li>
308:           <li>• Item four</li>
309:         </ul>
310:       </div>
311:     </div>
312: 
313:     <!-- Footer -->
314:     <p class="footer">
315:       [Project Name] • [Additional metadata]
316:     </p>
317:   </div>
318: </body>
319: </html>
320: 
The above content shows the entire, complete file contents of the requested file.

---

## 🤖 Antigravity 助手回答 (2026-07-09 19:22:05)

<details><summary><b>🛠️ 工具调用详情 (点击展开)</b></summary>

**调用工具**: `write_to_file`
```json
{
  "ArtifactMetadata": {
    "RequestFeedback": true,
    "Summary": "生成基于TabPFN与不确定性分析的边坡稳定性评估摘要流程图HTML文件。该流程图展示了从特征扩展、TabPFN预测、三重不确定性量化、安全分流门控、一级与二级判定，到最终PSCC-DR协同校准决策的完整流程。",
    "UserFacing": true
  },
  "CodeContent": "<!DOCTYPE html>\n<html lang=\"zh-CN\">\n<head>\n  <meta charset=\"UTF-8\">\n  <meta name=\"viewport\" content=\"width=device-width, initial-scale=1.0\">\n  <title>基于TabPFN的边坡稳定性评估摘要流程图</title>\n  <link href=\"https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=JetBrains+Mono:wght@400;500;600&display=swap\" rel=\"stylesheet\">\n  <style>\n    * {\n      margin: 0;\n      padding: 0;\n      box-sizing: border-box;\n    }\n    \n    body {\n      font-family: 'Inter', -apple-system, BlinkMacSystemFont, \"Segoe UI\", Roboto, sans-serif;\n      background: #090d16;\n      min-height: 100vh;\n      padding: 2.5rem 1.5rem;\n      color: #f8fafc;\n      display: flex;\n      flex-direction: column;\n      justify-content: space-between;\n    }\n    \n    .container {\n      max-width: 1100px;\n      margin: 0 auto;\n      width: 100%;\n    }\n    \n    .header {\n      margin-bottom: 2.5rem;\n      text-align: center;\n    }\n    \n    .header-row {\n      display: inline-flex;\n      align-items: center;\n      gap: 0.75rem;\n      margin-bottom: 0.75rem;\n      background: rgba(34, 211, 238, 0.05);\n      padding: 0.5rem 1.25rem;\n      border-radius: 9999px;\n      border: 1px solid rgba(34, 211, 238, 0.15);\n    }\n    \n    .pulse-dot {\n      width: 8px;\n      height: 8px;\n      background: #22d3ee;\n      border-radius: 50%;\n      box-shadow: 0 0 12px #22d3ee;\n      animation: pulse 2s infinite;\n    }\n    \n    @keyframes pulse {\n      0%, 100% { opacity: 1; transform: scale(1); }\n      50% { opacity: 0.4; transform: scale(0.85); }\n    }\n    \n    h1 {\n      font-size: 1.15rem;\n      font-weight: 600;\n      letter-spacing: 0.05em;\n      color: #22d3ee;\n      text-transform: uppercase;\n    }\n    \n    .main-title {\n      font-size: 2rem;\n      font-weight: 700;\n      background: linear-gradient(135deg, #ffffff 30%, #94a3b8 100%);\n      -webkit-background-clip: text;\n      -webkit-text-fill-color: transparent;\n      margin-top: 0.5rem;\n      margin-bottom: 0.5rem;\n    }\n    \n    .subtitle {\n      color: #64748b;\n      font-size: 0.95rem;\n      max-width: 700px;\n      margin: 0 auto;\n      line-height: 1.6;\n    }\n    \n    .diagram-card {\n      background: rgba(15, 23, 42, 0.4);\n      border-radius: 1.25rem;\n      border: 1px solid rgba(30, 41, 59, 0.7);\n      padding: 2rem;\n      box-shadow: 0 25px 50px -12px rgba(0, 0, 0, 0.5);\n      backdrop-filter: blur(12px);\n      margin-bottom: 2.5rem;\n      overflow-x: auto;\n    }\n    \n    svg {\n      width: 100%;\n      min-width: 950px;\n      height: auto;\n      display: block;\n    }\n    \n    .cards {\n      display: grid;\n      grid-template-columns: repeat(auto-fit, minmax(300px, 1fr));\n      gap: 1.5rem;\n    }\n    \n    .card {\n      background: rgba(15, 23, 42, 0.3);\n      border-radius: 1rem;\n      border: 1px solid rgba(30, 41, 59, 0.5);\n      padding: 1.5rem;\n      transition: all 0.3s ease;\n    }\n    \n    .card:hover {\n      transform: translateY(-4px);\n      border-color: rgba(51, 65, 85, 0.8);\n      background: rgba(15, 23, 42, 0.5);\n    }\n    \n    .card-header {\n      display: flex;\n      align-items: center;\n      gap: 0.75rem;\n      margin-bottom: 1rem;\n      border-bottom: 1px solid rgba(30, 41, 59, 0.5);\n      padding-bottom: 0.75rem;\n    }\n    \n    .card-dot {\n      width: 10px;\n      height: 10px;\n      border-radius: 50%;\n    }\n    \n    .card-dot.cyan { background: #22d3ee; box-shadow: 0 0 8px rgba(34, 211, 238, 0.5); }\n    .card-dot.emerald { background: #34d399; box-shadow: 0 0 8px rgba(52, 211, 153, 0.5); }\n    .card-dot.amber { background: #fbbf24; box-shadow: 0 0 8px rgba(251, 191, 36, 0.5); }\n    .card-dot.rose { background: #fb7185; box-shadow: 0 0 8px rgba(251, 113, 133, 0.5); }\n    .card-dot.violet { background: #a78bfa; box-shadow: 0 0 8px rgba(167, 139, 250, 0.5); }\n    \n    .card h3 {\n      font-size: 1rem;\n      font-weight: 600;\n      color: #e2e8f0;\n    }\n    \n    .card ul {\n      list-style: none;\n      color: #94a3b8;\n      font-size: 0.85rem;\n      line-height: 1.6;\n    }\n    \n    .card li {\n      margin-bottom: 0.5rem;\n      display: flex;\n      align-items: flex-start;\n      gap: 0.5rem;\n    }\n    \n    .card li::before {\n      content: \"•\";\n      color: currentColor;\n      font-weight: bold;\n    }\n    \n    .footer {\n      text-align: center;\n      margin-top: 3rem;\n      color: #475569;\n      font-size: 0.8rem;\n      border-top: 1px solid rgba(30, 41, 59, 0.3);\n      padding-top: 1.5rem;\n    }\n    \n    .code-font {\n      font-family: 'JetBrains Mono', monospace;\n      font-size: 90%;\n    }\n  </style>\n</head>\n<body>\n  <div class=\"container\">\n    <!-- Header -->\n    <div class=\"header\">\n      <div class=\"header-row\">\n        <div class=\"pulse-dot\"></div>\n        <h1>论文摘要流程可视化</h1>\n      </div>\n      <div class=\"main-title\">风险感知分层决策与主动安全分流框架</div>\n      <p class=\"subtitle\">\n        针对边坡稳定性智能评估中高昂且不对称的错误成本（\\(FN \\gg FP\\)），该框架融合表格基础模型 TabPFN、三重不确定性量化（Model, OOD, Phys）以及极限平衡物理分析，实现主动安全拦截与校准。\n      </p>\n    </div>\n\n    <!-- Main Diagram -->\n    <div class=\"diagram-card\">\n      <svg viewBox=\"0 0 1020 620\" xmlns=\"http://www.w3.org/2000/svg\">\n        <!-- Definitions -->\n        <defs>\n          <!-- Glow Filters for Premium Look -->\n          <filter id=\"glow-cyan\" x=\"-20%\" y=\"-20%\" width=\"140%\" height=\"140%\">\n            <feGaussianBlur stdDeviation=\"6\" result=\"blur\" />\n            <feComposite in=\"SourceGraphic\" in2=\"blur\" operator=\"over\" />\n          </filter>\n          <filter id=\"glow-rose\" x=\"-20%\" y=\"-20%\" width=\"140%\" height=\"140%\">\n            <feGaussianBlur stdDeviation=\"6\" result=\"blur\" />\n            <feComposite in=\"SourceGraphic\" in2=\"blur\" operator=\"over\" />\n          </filter>\n          <filter id=\"glow-emerald\" x=\"-20%\" y=\"-20%\" width=\"140%\" height=\"140%\">\n            <feGaussianBlur stdDeviation=\"6\" result=\"blur\" />\n            <feComposite in=\"SourceGraphic\" in2=\"blur\" operator=\"over\" />\n          </filter>\n          <filter id=\"glow-violet\" x=\"-20%\" y=\"-20%\" width=\"140%\" height=\"140%\">\n            <feGaussianBlur stdDeviation=\"6\" result=\"blur\" />\n            <feComposite in=\"SourceGraphic\" in2=\"blur\" operator=\"over\" />\n          </filter>\n          \n          <marker id=\"arrowhead\" markerWidth=\"8\" markerHeight=\"6\" refX=\"7.5\" refY=\"3\" orient=\"auto\">\n            <polygon points=\"0 0, 8 3, 0 6\" fill=\"#475569\" />\n          </marker>\n          <marker id=\"arrowhead-rose\" markerWidth=\"8\" markerHeight=\"6\" refX=\"7.5\" refY=\"3\" orient=\"auto\">\n            <polygon points=\"0 0, 8 3, 0 6\" fill=\"#fb7185\" />\n          </marker>\n          <marker id=\"arrowhead-emerald\" markerWidth=\"8\" markerHeight=\"6\" refX=\"7.5\" refY=\"3\" orient=\"auto\">\n            <polygon points=\"0 0, 8 3, 0 6\" fill=\"#34d399\" />\n          </marker>\n          \n          <!-- Background Grid -->\n          <pattern id=\"grid\" width=\"40\" height=\"40\" patternUnits=\"userSpaceOnUse\">\n            <path d=\"M 40 0 L 0 0 0 40\" fill=\"none\" stroke=\"#141b2e\" stroke-width=\"0.75\"/>\n          </pattern>\n        </defs>\n\n        <!-- Background -->\n        <rect width=\"100%\" height=\"100%\" fill=\"url(#grid)\" rx=\"10\"/>\n\n        <!-- ========================================== -->\n        <!-- 1. FEATURE INPUT & PHYSICAL EXTENSION (Left) -->\n        <!-- ========================================== -->\n        <!-- Double-rect mask for background opacity -->\n        <rect x=\"30\" y=\"160\" width=\"190\" height=\"280\" rx=\"8\" fill=\"#0b1120\" stroke=\"#475569\" stroke-width=\"1.5\"/>\n        <rect x=\"30\" y=\"160\" width=\"190\" height=\"280\" rx=\"8\" fill=\"rgba(71, 85, 105, 0.05)\" stroke=\"none\"/>\n        <text x=\"125\" y=\"188\" fill=\"#e2e8f0\" font-size=\"12\" font-weight=\"700\" text-anchor=\"middle\">1. 特征输入与物理扩展</text>\n        \n        <!-- Nested Box A: 6D Raw Features -->\n        <rect x=\"45\" y=\"210\" width=\"160\" height=\"95\" rx=\"6\" fill=\"#0f172a\" stroke=\"#64748b\" stroke-width=\"1\"/>\n        <text x=\"125\" y=\"228\" fill=\"#94a3b8\" font-size=\"10\" font-weight=\"600\" text-anchor=\"middle\">原始边坡几何/力学特征 (6D)</text>\n        <text x=\"55\" y=\"248\" fill=\"#cbd5e1\" font-size=\"9\" font-family=\"JetBrains Mono\">&#8226; &gamma; (重度)   &nbsp; c (黏聚力)</text>\n        <text x=\"55\" y=\"264\" fill=\"#cbd5e1\" font-size=\"9\" font-family=\"JetBrains Mono\">&#8226; &phi; (内摩擦角) &nbsp; &beta; (坡角)</text>\n        <text x=\"55\" y=\"280\" fill=\"#cbd5e1\" font-size=\"9\" font-family=\"JetBrains Mono\">&#8226; H (坡高)     &nbsp; ru (水压比)</text>\n\n        <!-- Nested Box B: Multi-fidelity Physics -->\n        <rect x=\"45\" y=\"325\" width=\"160\" height=\"95\" rx=\"6\" fill=\"#0f172a\" stroke=\"#fbbf24\" stroke-width=\"1\"/>\n        <text x=\"125\" y=\"343\" fill=\"#fbbf24\" font-size=\"10\" font-weight=\"600\" text-anchor=\"middle\">多保真物理安全系数 (3D)</text>\n        <text x=\"55\" y=\"365\" fill=\"#cbd5e1\" font-size=\"9\" font-family=\"JetBrains Mono\">&#8226; Fs_Swedish (瑞典条分法)</text>\n        <text x=\"55\" y=\"381\" fill=\"#cbd5e1\" font-size=\"9\" font-family=\"JetBrains Mono\">&#8226; Fs_Bishop (修正毕肖普法)</text>\n        <text x=\"55\" y=\"397\" fill=\"#cbd5e1\" font-size=\"9\" font-family=\"JetBrains Mono\">&#8226; Fs_FEM (有限元强度折减)</text>\n\n        <!-- Output indicator (9D) -->\n        <text x=\"125\" y=\"458\" fill=\"#94a3b8\" font-size=\"9\" font-style=\"italic\" text-anchor=\"middle\">联合重构特征向量 &isin; R&#8313;</text>\n\n        <!-- ========================================== -->\n        <!-- 2. TABPFN PROBABILISTIC ENGINE (Center-Left) -->\n        <!-- ========================================== -->\n        <rect x=\"270\" y=\"255\" width=\"170\" height=\"90\" rx=\"8\" fill=\"#071a2e\" stroke=\"#22d3ee\" stroke-width=\"1.5\" filter=\"url(#glow-cyan)\"/>\n        <text x=\"355\" y=\"282\" fill=\"#fff\" font-size=\"13\" font-weight=\"700\" text-anchor=\"middle\">TabPFN 贝叶斯表格模型</text>\n        <text x=\"355\" y=\"302\" fill=\"#22d3ee\" font-size=\"9\" font-weight=\"600\" text-anchor=\"middle\">[核心概率预测引擎]</text>\n        <text x=\"355\" y=\"324\" fill=\"#94a3b8\" font-size=\"9\" text-anchor=\"middle\">免调参前向自注意力推理</text>\n\n        <!-- Arrow 1 -> 2 -->\n        <line x1=\"220\" y1=\"300\" x2=\"262\" y2=\"300\" stroke=\"#64748b\" stroke-width=\"1.5\" marker-end=\"url(#arrowhead)\"/>\n\n        <!-- ========================================== -->\n        <!-- 3. UNCERTAINTY QUANTIFICATION (Center) -->\n        <!-- ========================================== -->\n        <rect x=\"490\" y=\"225\" width=\"200\" height=\"150\" rx=\"8\" fill=\"#1b120c\" stroke=\"#fbbf24\" stroke-width=\"1.5\"/>\n        <text x=\"590\" y=\"248\" fill=\"#fbbf24\" font-size=\"12\" font-weight=\"700\" text-anchor=\"middle\">2. 三重不确定性量化</text>\n        <line x1=\"510\" y1=\"258\" x2=\"670\" y2=\"258\" stroke=\"rgba(251, 191, 36, 0.2)\" stroke-width=\"1\"/>\n        \n        <text x=\"505\" y=\"278\" fill=\"#cbd5e1\" font-size=\"10\" font-weight=\"500\">&#8226; 模型犹豫度 (U_Model)</text>\n        <text x=\"517\" y=\"293\" fill=\"#64748b\" font-size=\"8\">衡量TabPFN边界概率发散程度</text>\n\n        <text x=\"505\" y=\"313\" fill=\"#cbd5e1\" font-size=\"10\" font-weight=\"500\">&#8226; 流形未知度 (U_OOD)</text>\n        <text x=\"517\" y=\"328\" fill=\"#64748b\" font-size=\"8\">利用余弦距离度量特征偏离度</text>\n\n        <text x=\"505\" y=\"348\" fill=\"#cbd5e1\" font-size=\"10\" font-weight=\"500\">&#8226; 力学背离差 (U_Phys)</text>\n        <text x=\"517\" y=\"363\" fill=\"#64748b\" font-size=\"8\">数据预测与物理安全系数的背离度</text>\n\n        <!-- Arrow 2 -> 3 -->\n        <line x1=\"440\" y1=\"300\" x2=\"482\" y2=\"300\" stroke=\"#22d3ee\" stroke-width=\"1.5\" marker-end=\"url(#arrowhead)\"/>\n        <text x=\"465\" y=\"290\" fill=\"#22d3ee\" font-size=\"9\" font-family=\"JetBrains Mono\" text-anchor=\"middle\">Pf_raw</text>\n\n        <!-- ========================================== -->\n        <!-- 4. SAFETY DISPATCH GATEWAY (Center-Right) -->\n        <!-- ========================================== -->\n        <!-- Custom Diamond / Hexagonal decision box -->\n        <polygon points=\"740,300 810,260 880,300 810,340\" fill=\"#240c14\" stroke=\"#fb7185\" stroke-width=\"2\" filter=\"url(#glow-rose)\"/>\n        <text x=\"810\" y=\"296\" fill=\"#fff\" font-size=\"11\" font-weight=\"700\" text-anchor=\"middle\">风险分流门控</text>\n        <text x=\"810\" y=\"313\" fill=\"#fb7185\" font-size=\"10\" font-family=\"JetBrains Mono\" font-weight=\"600\" text-anchor=\"middle\">RI &ge; &tau; ?</text>\n\n        <!-- Arrow 3 -> 4 -->\n        <line x1=\"690\" y1=\"300\" x2=\"732\" y2=\"300\" stroke=\"#fbbf24\" stroke-width=\"1.5\" marker-end=\"url(#arrowhead)\"/>\n        <text x=\"711\" y=\"290\" fill=\"#fbbf24\" font-size=\"9\" text-anchor=\"middle\">RI指数</text>\n\n        <!-- ========================================== -->\n        <!-- 5. LEVEL 1 DECISION ZONE (Top-Right) -->\n        <!-- ========================================== -->\n        <rect x=\"715\" y=\"70\" width=\"190\" height=\"110\" rx=\"8\" fill=\"#042116\" stroke=\"#34d399\" stroke-width=\"1.5\" filter=\"url(#glow-emerald)\"/>\n        <text x=\"810\" y=\"95\" fill=\"#34d399\" font-size=\"13\" font-weight=\"700\" text-anchor=\"middle\">一级判定区 (直接决策)</text>\n        <line x1=\"730\" y1=\"108\" x2=\"890\" y2=\"108\" stroke=\"rgba(52, 211, 153, 0.2)\" stroke-width=\"1\"/>\n        <text x=\"730\" y=\"128\" fill=\"#cbd5e1\" font-size=\"9\">&#8226; 置信水平极高，直接输出决策</text>\n        <text x=\"730\" y=\"144\" fill=\"#cbd5e1\" font-size=\"9\">&#8226; 拦截了 90%+ 的低风险样本</text>\n        <text x=\"730\" y=\"160\" fill=\"#cbd5e1\" font-size=\"9\">&#8226; 维持高标称准确率 &amp; 低计算量</text>\n\n        <!-- Arrow 4 -> 5 (Upward) -->\n        <line x1=\"810\" y1=\"260\" x2=\"810\" y2=\"188\" stroke=\"#34d399\" stroke-width=\"1.5\" marker-end=\"url(#arrowhead-emerald)\"/>\n        <text x=\"825\" y=\"220\" fill=\"#34d399\" font-size=\"9\" font-weight=\"600\">否 (低风险)</text>\n\n        <!-- ========================================== -->\n        <!-- 6. LEVEL 2 DECISION ZONE (Bottom-Right) -->\n        <!-- ========================================== -->\n        <rect x=\"715\" y=\"420\" width=\"190\" height=\"120\" rx=\"8\" fill=\"#180e29\" stroke=\"#a78bfa\" stroke-width=\"1.5\" filter=\"url(#glow-violet)\"/>\n        <text x=\"810\" y=\"445\" fill=\"#a78bfa\" font-size=\"13\" font-weight=\"700\" text-anchor=\"middle\">二级判定区 (物理复核)</text>\n        <line x1=\"730\" y1=\"458\" x2=\"890\" y2=\"458\" stroke=\"rgba(167, 139, 250, 0.2)\" stroke-width=\"1\"/>\n        <text x=\"730\" y=\"478\" fill=\"#cbd5e1\" font-size=\"9\">&#8226; 高风险/边界不确定样本分流</text>\n        <text x=\"730\" y=\"494\" fill=\"#cbd5e1\" font-size=\"9\">&#8226; 极限平衡安全系数 Bishop 重算</text>\n        <text x=\"730\" y=\"510\" fill=\"#cbd5e1\" font-size=\"9\">&#8226; 触发有限元 (FEM) 物理双重校验</text>\n        <text x=\"730\" y=\"526\" fill=\"#fb7185\" font-size=\"9\" font-weight=\"600\">&#8226; 主动拦截黑天鹅漏警点 (FN)</text>\n\n        <!-- Arrow 4 -> 6 (Downward) -->\n        <line x1=\"810\" y1=\"340\" x2=\"810\" y2=\"412\" stroke=\"#fb7185\" stroke-width=\"1.5\" marker-end=\"url(#arrowhead-rose)\"/>\n        <text x=\"825\" y=\"380\" fill=\"#fb7185\" font-size=\"9\" font-weight=\"600\">是 (安全分流)</text>\n\n        <!-- ========================================== -->\n        <!-- 7. PSCC-DR COLLABORATIVE CALIBRATION (Bottom-Center) -->\n        <!-- ========================================== -->\n        <rect x=\"440\" y=\"420\" width=\"220\" height=\"120\" rx=\"8\" fill=\"#240c14\" stroke=\"#fb7185\" stroke-width=\"1.5\"/>\n        <text x=\"550\" y=\"445\" fill=\"#fb7185\" font-size=\"13\" font-weight=\"700\" text-anchor=\"middle\">3. PSCC-DR 协同决策与校准</text>\n        <line x1=\"455\" y1=\"458\" x2=\"645\" y2=\"458\" stroke=\"rgba(251, 113, 133, 0.2)\" stroke-width=\"1\"/>\n        \n        <text x=\"455\" y=\"478\" fill=\"#cbd5e1\" font-size=\"9\">&#8226; 物理失稳概率门控自适应融合</text>\n        <text x=\"467\" y=\"492\" fill=\"#94a3b8\" font-size=\"8\">P_cal = (1-w)*P_raw + w*P_phys</text>\n        \n        <text x=\"455\" y=\"510\" fill=\"#cbd5e1\" font-size=\"9\">&#8226; 分割保形预测可靠性诊断 (Conformal)</text>\n        <text x=\"455\" y=\"526\" fill=\"#cbd5e1\" font-size=\"9\">&#8226; 输出 PURM 风险矩阵四级决策</text>\n\n        <!-- Arrow 6 -> 7 (Leftward) -->\n        <line x1=\"715\" y1=\"480\" x2=\"668\" y2=\"480\" stroke=\"#a78bfa\" stroke-width=\"1.5\" marker-end=\"url(#arrowhead)\"/>\n        <text x=\"691\" y=\"474\" fill=\"#a78bfa\" font-size=\"8\" text-anchor=\"middle\">物理复核结果</text>\n\n        <!-- Outer Boundary for Risk-Aware Framework -->\n        <rect x=\"250\" y=\"40\" width=\"750\" height=\"520\" rx=\"12\" fill=\"none\" stroke=\"#334155\" stroke-width=\"1\" stroke-dasharray=\"6,6\"/>\n        <text x=\"260\" y=\"58\" fill=\"#64748b\" font-size=\"10\" font-weight=\"600\">风险感知分层决策与主动安全分流框架 (Risk-Aware Hierarchical Decision Framework)</text>\n\n        <!-- ========================================== -->\n        <!-- LEGEND (Bottom Left Inside Grid) -->\n        <!-- ========================================== -->\n        <g transform=\"translate(30, 480)\">\n          <text x=\"0\" y=\"10\" fill=\"#94a3b8\" font-size=\"9\" font-weight=\"600\">图例说明</text>\n          \n          <rect x=\"0\" y=\"20\" width=\"12\" height=\"8\" rx=\"1.5\" fill=\"#071a2e\" stroke=\"#22d3ee\" stroke-width=\"1\"/>\n          <text x=\"18\" y=\"27\" fill=\"#64748b\" font-size=\"8\">TabPFN概率核心</text>\n\n          <rect x=\"0\" y=\"32\" width=\"12\" height=\"8\" rx=\"1.5\" fill=\"#1b120c\" stroke=\"#fbbf24\" stroke-width=\"1\"/>\n          <text x=\"18\" y=\"39\" fill=\"#64748b\" font-size=\"8\">不确定性评估层</text>\n\n          <rect x=\"0\" y=\"44\" width=\"12\" height=\"8\" rx=\"1.5\" fill=\"#180e29\" stroke=\"#a78bfa\" stroke-width=\"1\"/>\n          <text x=\"18\" y=\"51\" fill=\"#64748b\" font-size=\"8\">物理复核与重算</text>\n\n          <rect x=\"0\" y=\"56\" width=\"12\" height=\"8\" rx=\"1.5\" fill=\"#240c14\" stroke=\"#fb7185\" stroke-width=\"1\"/>\n          <text x=\"18\" y=\"63\" fill=\"#64748b\" font-size=\"8\">风险拦截/门控融合</text>\n        </g>\n      </svg>\n    </div>\n\n    <!-- Info Cards -->\n    <div class=\"cards\">\n      <div class=\"card\">\n        <div class=\"card-header\">\n          <div class=\"card-dot cyan\"></div>\n          <h3>贝叶斯表格自注意力引擎 (TabPFN)</h3>\n        </div>\n        <ul>\n          <li><strong>元学习前向推理</strong>：无需在具体下游任务上重新调参，在小样本表格数据上具有出色的拟合能力与保形概率估计。</li>\n          <li><strong>自注意力权重机制</strong>：自动根据几何相似度分配样本决策权重，输出稳定的原始失稳概率。</li>\n        </ul>\n      </div>\n\n      <div class=\"card\">\n        <div class=\"card-header\">\n          <div class=\"card-dot amber\"></div>\n          <h3>三重不确定性量化 & 安全分流</h3>\n        </div>\n        <ul>\n          <li><strong>犹豫度 + 未知度 + 力学背离差</strong>：全方位捕捉数据边界混淆、未知流形区域以及算法与传统力学规律的冲突。</li>\n          <li><strong>主动安全分流</strong>：定义风险指数 RI，当判断信心不足或处于敏感边界时，自适应分流至二级物理极限平衡与有限元复核区。</li>\n        </ul>\n      </div>\n\n      <div class=\"card\">\n        <div class=\"card-header\">\n          <div class=\"card-dot rose\"></div>\n          <h3>PSCC-DR 协同决策与工程矩阵 (PURM)</h3>\n        </div>\n        <ul>\n          <li><strong>物理概率门控融合</strong>：利用 Bishop 物理安全系数生成物理失稳概率，作为纠偏底线，在灰色高风险区占据更大融合权重。</li>\n          <li><strong>PURM 风险决策矩阵</strong>：划分 4 个风险等级与 3 个不确定性层级，为工程设计、补充复核、加固监测等决策提供审慎科学依据。</li>\n        </ul>\n      </div>\n    </div>\n\n    <!-- Footer -->\n    <p class=\"footer\">\n      李俊赞 等 • 基于TabPFN与不确定性分析的边坡稳定性评估 • 摘要流程展示\n    </p>\n  </div>\n</body>\n</html>\n",
  "Description": "创建 cas_mfpgarf_CN_abstract_flowchart.html，基于论文中提出的“风险感知分层决策与主动安全分流框架”和“PSCC-DR 物理-数据协同校准”流程，生成精美的、可交互的高保真 SVG 摘要流程图。包含美观的暗色科技风排版、三重不确定性量化说明和安全门控分流示意。",
  "Overwrite": true,
  "TargetFile": "C:\\JunzanLi_project\\岩土时序\\junzan\\paper\\cas_mfpgarf_CN_abstract_flowchart.html"
}
```

</details>

---

> ℹ️ **系统消息**: Created At: 2026-07-09T11:22:22Z
Error invalid tool call: There was a problem parsing the tool call. 
Error Message: model output error: invalid tool call error (invalid_args) C:\JunzanLi_project\岩土时序\junzan\paper\cas_mfpgarf_CN_abstract_flowchart.html is not a valid artifact path; artifacts must be in C:\Users\12830\.gemini\antigravity\brain\6d401467-1ac2-4655-a1f0-00797dd790ac/ 
Guidance: You are trying to correct your previous tool call error, you must focus on fixing the failed tool call with sequential tool calls and try again. Do not do parallel tool calls and if you are fixing multiple tool calls, do them one at a time. Do not apologize. 
Retries remaining: 4.

## 🤖 Antigravity 助手回答 (2026-07-09 19:22:22)

<details><summary><b>🛠️ 工具调用详情 (点击展开)</b></summary>

**调用工具**: `write_to_file`
```json
{
  "CodeContent": "<!DOCTYPE html>\n<html lang=\"zh-CN\">\n<head>\n  <meta charset=\"UTF-8\">\n  <meta name=\"viewport\" content=\"width=device-width, initial-scale=1.0\">\n  <title>基于TabPFN的边坡稳定性评估摘要流程图</title>\n  <link href=\"https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=JetBrains+Mono:wght@400;500;600&display=swap\" rel=\"stylesheet\">\n  <style>\n    * {\n      margin: 0;\n      padding: 0;\n      box-sizing: border-box;\n    }\n    \n    body {\n      font-family: 'Inter', -apple-system, BlinkMacSystemFont, \"Segoe UI\", Roboto, sans-serif;\n      background: #090d16;\n      min-height: 100vh;\n      padding: 2.5rem 1.5rem;\n      color: #f8fafc;\n      display: flex;\n      flex-direction: column;\n      justify-content: space-between;\n    }\n    \n    .container {\n      max-width: 1100px;\n      margin: 0 auto;\n      width: 100%;\n    }\n    \n    .header {\n      margin-bottom: 2.5rem;\n      text-align: center;\n    }\n    \n    .header-row {\n      display: inline-flex;\n      align-items: center;\n      gap: 0.75rem;\n      margin-bottom: 0.75rem;\n      background: rgba(34, 211, 238, 0.05);\n      padding: 0.5rem 1.25rem;\n      border-radius: 9999px;\n      border: 1px solid rgba(34, 211, 238, 0.15);\n    }\n    \n    .pulse-dot {\n      width: 8px;\n      height: 8px;\n      background: #22d3ee;\n      border-radius: 50%;\n      box-shadow: 0 0 12px #22d3ee;\n      animation: pulse 2s infinite;\n    }\n    \n    @keyframes pulse {\n      0%, 100% { opacity: 1; transform: scale(1); }\n      50% { opacity: 0.4; transform: scale(0.85); }\n    }\n    \n    h1 {\n      font-size: 1.15rem;\n      font-weight: 600;\n      letter-spacing: 0.05em;\n      color: #22d3ee;\n      text-transform: uppercase;\n    }\n    \n    .main-title {\n      font-size: 2rem;\n      font-weight: 700;\n      background: linear-gradient(135deg, #ffffff 30%, #94a3b8 100%);\n      -webkit-background-clip: text;\n      -webkit-text-fill-color: transparent;\n      margin-top: 0.5rem;\n      margin-bottom: 0.5rem;\n    }\n    \n    .subtitle {\n      color: #64748b;\n      font-size: 0.95rem;\n      max-width: 700px;\n      margin: 0 auto;\n      line-height: 1.6;\n    }\n    \n    .diagram-card {\n      background: rgba(15, 23, 42, 0.4);\n      border-radius: 1.25rem;\n      border: 1px solid rgba(30, 41, 59, 0.7);\n      padding: 2rem;\n      box-shadow: 0 25px 50px -12px rgba(0, 0, 0, 0.5);\n      backdrop-filter: blur(12px);\n      margin-bottom: 2.5rem;\n      overflow-x: auto;\n    }\n    \n    svg {\n      width: 100%;\n      min-width: 950px;\n      height: auto;\n      display: block;\n    }\n    \n    .cards {\n      display: grid;\n      grid-template-columns: repeat(auto-fit, minmax(300px, 1fr));\n      gap: 1.5rem;\n    }\n    \n    .card {\n      background: rgba(15, 23, 42, 0.3);\n      border-radius: 1rem;\n      border: 1px solid rgba(30, 41, 59, 0.5);\n      padding: 1.5rem;\n      transition: all 0.3s ease;\n    }\n    \n    .card:hover {\n      transform: translateY(-4px);\n      border-color: rgba(51, 65, 85, 0.8);\n      background: rgba(15, 23, 42, 0.5);\n    }\n    \n    .card-header {\n      display: flex;\n      align-items: center;\n      gap: 0.75rem;\n      margin-bottom: 1rem;\n      border-bottom: 1px solid rgba(30, 41, 59, 0.5);\n      padding-bottom: 0.75rem;\n    }\n    \n    .card-dot {\n      width: 10px;\n      height: 10px;\n      border-radius: 50%;\n    }\n    \n    .card-dot.cyan { background: #22d3ee; box-shadow: 0 0 8px rgba(34, 211, 238, 0.5); }\n    .card-dot.emerald { background: #34d399; box-shadow: 0 0 8px rgba(52, 211, 153, 0.5); }\n    .card-dot.amber { background: #fbbf24; box-shadow: 0 0 8px rgba(251, 191, 36, 0.5); }\n    .card-dot.rose { background: #fb7185; box-shadow: 0 0 8px rgba(251, 113, 133, 0.5); }\n    .card-dot.violet { background: #a78bfa; box-shadow: 0 0 8px rgba(167, 139, 250, 0.5); }\n    \n    .card h3 {\n      font-size: 1rem;\n      font-weight: 600;\n      color: #e2e8f0;\n    }\n    \n    .card ul {\n      list-style: none;\n      color: #94a3b8;\n      font-size: 0.85rem;\n      line-height: 1.6;\n    }\n    \n    .card li {\n      margin-bottom: 0.5rem;\n      display: flex;\n      align-items: flex-start;\n      gap: 0.5rem;\n    }\n    \n    .card li::before {\n      content: \"•\";\n      color: currentColor;\n      font-weight: bold;\n    }\n    \n    .footer {\n      text-align: center;\n      margin-top: 3rem;\n      color: #475569;\n      font-size: 0.8rem;\n      border-top: 1px solid rgba(30, 41, 59, 0.3);\n      padding-top: 1.5rem;\n    }\n    \n    .code-font {\n      font-family: 'JetBrains Mono', monospace;\n      font-size: 90%;\n    }\n  </style>\n</head>\n<body>\n  <div class=\"container\">\n    <!-- Header -->\n    <div class=\"header\">\n      <div class=\"header-row\">\n        <div class=\"pulse-dot\"></div>\n        <h1>论文摘要流程可视化</h1>\n      </div>\n      <div class=\"main-title\">风险感知分层决策与主动安全分流框架</div>\n      <p class=\"subtitle\">\n        针对边坡稳定性智能评估中高昂且不对称的错误成本（\\(FN \\gg FP\\)），该框架融合表格基础模型 TabPFN、三重不确定性量化（Model, OOD, Phys）以及极限平衡物理分析，实现主动安全拦截与校准。\n      </p>\n    </div>\n\n    <!-- Main Diagram -->\n    <div class=\"diagram-card\">\n      <svg viewBox=\"0 0 1020 620\" xmlns=\"http://www.w3.org/2000/svg\">\n        <!-- Definitions -->\n        <defs>\n          <!-- Glow Filters for Premium Look -->\n          <filter id=\"glow-cyan\" x=\"-20%\" y=\"-20%\" width=\"140%\" height=\"140%\">\n            <feGaussianBlur stdDeviation=\"6\" result=\"blur\" />\n            <feComposite in=\"SourceGraphic\" in2=\"blur\" operator=\"over\" />\n          </filter>\n          <filter id=\"glow-rose\" x=\"-20%\" y=\"-20%\" width=\"140%\" height=\"140%\">\n            <feGaussianBlur stdDeviation=\"6\" result=\"blur\" />\n            <feComposite in=\"SourceGraphic\" in2=\"blur\" operator=\"over\" />\n          </filter>\n          <filter id=\"glow-emerald\" x=\"-20%\" y=\"-20%\" width=\"140%\" height=\"140%\">\n            <feGaussianBlur stdDeviation=\"6\" result=\"blur\" />\n            <feComposite in=\"SourceGraphic\" in2=\"blur\" operator=\"over\" />\n          </filter>\n          <filter id=\"glow-violet\" x=\"-20%\" y=\"-20%\" width=\"140%\" height=\"140%\">\n            <feGaussianBlur stdDeviation=\"6\" result=\"blur\" />\n            <feComposite in=\"SourceGraphic\" in2=\"blur\" operator=\"over\" />\n          </filter>\n          \n          <marker id=\"arrowhead\" markerWidth=\"8\" markerHeight=\"6\" refX=\"7.5\" refY=\"3\" orient=\"auto\">\n            <polygon points=\"0 0, 8 3, 0 6\" fill=\"#475569\" />\n          </marker>\n          <marker id=\"arrowhead-rose\" markerWidth=\"8\" markerHeight=\"6\" refX=\"7.5\" refY=\"3\" orient=\"auto\">\n            <polygon points=\"0 0, 8 3, 0 6\" fill=\"#fb7185\" />\n          </marker>\n          <marker id=\"arrowhead-emerald\" markerWidth=\"8\" markerHeight=\"6\" refX=\"7.5\" refY=\"3\" orient=\"auto\">\n            <polygon points=\"0 0, 8 3, 0 6\" fill=\"#34d399\" />\n          </marker>\n          \n          <!-- Background Grid -->\n          <pattern id=\"grid\" width=\"40\" height=\"40\" patternUnits=\"userSpaceOnUse\">\n            <path d=\"M 40 0 L 0 0 0 40\" fill=\"none\" stroke=\"#141b2e\" stroke-width=\"0.75\"/>\n          </pattern>\n        </defs>\n\n        <!-- Background -->\n        <rect width=\"100%\" height=\"100%\" fill=\"url(#grid)\" rx=\"10\"/>\n\n        <!-- ========================================== -->\n        <!-- 1. FEATURE INPUT & PHYSICAL EXTENSION (Left) -->\n        <!-- ========================================== -->\n        <!-- Double-rect mask for background opacity -->\n        <rect x=\"30\" y=\"160\" width=\"190\" height=\"280\" rx=\"8\" fill=\"#0b1120\" stroke=\"#475569\" stroke-width=\"1.5\"/>\n        <rect x=\"30\" y=\"160\" width=\"190\" height=\"280\" rx=\"8\" fill=\"rgba(71, 85, 105, 0.05)\" stroke=\"none\"/>\n        <text x=\"125\" y=\"188\" fill=\"#e2e8f0\" font-size=\"12\" font-weight=\"700\" text-anchor=\"middle\">1. 特征输入与物理扩展</text>\n        \n        <!-- Nested Box A: 6D Raw Features -->\n        <rect x=\"45\" y=\"210\" width=\"160\" height=\"95\" rx=\"6\" fill=\"#0f172a\" stroke=\"#64748b\" stroke-width=\"1\"/>\n        <text x=\"125\" y=\"228\" fill=\"#94a3b8\" font-size=\"10\" font-weight=\"600\" text-anchor=\"middle\">原始边坡几何/力学特征 (6D)</text>\n        <text x=\"55\" y=\"248\" fill=\"#cbd5e1\" font-size=\"9\" font-family=\"JetBrains Mono\">&#8226; &gamma; (重度)   &nbsp; c (黏聚力)</text>\n        <text x=\"55\" y=\"264\" fill=\"#cbd5e1\" font-size=\"9\" font-family=\"JetBrains Mono\">&#8226; &phi; (内摩擦角) &nbsp; &beta; (坡角)</text>\n        <text x=\"55\" y=\"280\" fill=\"#cbd5e1\" font-size=\"9\" font-family=\"JetBrains Mono\">&#8226; H (坡高)     &nbsp; ru (水压比)</text>\n\n        <!-- Nested Box B: Multi-fidelity Physics -->\n        <rect x=\"45\" y=\"325\" width=\"160\" height=\"95\" rx=\"6\" fill=\"#0f172a\" stroke=\"#fbbf24\" stroke-width=\"1\"/>\n        <text x=\"125\" y=\"343\" fill=\"#fbbf24\" font-size=\"10\" font-weight=\"600\" text-anchor=\"middle\">多保真物理安全系数 (3D)</text>\n        <text x=\"55\" y=\"365\" fill=\"#cbd5e1\" font-size=\"9\" font-family=\"JetBrains Mono\">&#8226; Fs_Swedish (瑞典条分法)</text>\n        <text x=\"55\" y=\"381\" fill=\"#cbd5e1\" font-size=\"9\" font-family=\"JetBrains Mono\">&#8226; Fs_Bishop (修正毕肖普法)</text>\n        <text x=\"55\" y=\"397\" fill=\"#cbd5e1\" font-size=\"9\" font-family=\"JetBrains Mono\">&#8226; Fs_FEM (有限元强度折减)</text>\n\n        <!-- Output indicator (9D) -->\n        <text x=\"125\" y=\"458\" fill=\"#94a3b8\" font-size=\"9\" font-style=\"italic\" text-anchor=\"middle\">联合重构特征向量 &isin; R&#8313;</text>\n\n        <!-- ========================================== -->\n        <!-- 2. TABPFN PROBABILISTIC ENGINE (Center-Left) -->\n        <!-- ========================================== -->\n        <rect x=\"270\" y=\"255\" width=\"170\" height=\"90\" rx=\"8\" fill=\"#071a2e\" stroke=\"#22d3ee\" stroke-width=\"1.5\" filter=\"url(#glow-cyan)\"/>\n        <text x=\"355\" y=\"282\" fill=\"#fff\" font-size=\"13\" font-weight=\"700\" text-anchor=\"middle\">TabPFN 贝叶斯表格模型</text>\n        <text x=\"355\" y=\"302\" fill=\"#22d3ee\" font-size=\"9\" font-weight=\"600\" text-anchor=\"middle\">[核心概率预测引擎]</text>\n        <text x=\"355\" y=\"324\" fill=\"#94a3b8\" font-size=\"9\" text-anchor=\"middle\">免调参前向自注意力推理</text>\n\n        <!-- Arrow 1 -> 2 -->\n        <line x1=\"220\" y1=\"300\" x2=\"262\" y2=\"300\" stroke=\"#64748b\" stroke-width=\"1.5\" marker-end=\"url(#arrowhead)\"/>\n\n        <!-- ========================================== -->\n        <!-- 3. UNCERTAINTY QUANTIFICATION (Center) -->\n        <!-- ========================================== -->\n        <rect x=\"490\" y=\"225\" width=\"200\" height=\"150\" rx=\"8\" fill=\"#1b120c\" stroke=\"#fbbf24\" stroke-width=\"1.5\"/>\n        <text x=\"590\" y=\"248\" fill=\"#fbbf24\" font-size=\"12\" font-weight=\"700\" text-anchor=\"middle\">2. 三重不确定性量化</text>\n        <line x1=\"510\" y1=\"258\" x2=\"670\" y2=\"258\" stroke=\"rgba(251, 191, 36, 0.2)\" stroke-width=\"1\"/>\n        \n        <text x=\"505\" y=\"278\" fill=\"#cbd5e1\" font-size=\"10\" font-weight=\"500\">&#8226; 模型犹豫度 (U_Model)</text>\n        <text x=\"517\" y=\"293\" fill=\"#64748b\" font-size=\"8\">衡量TabPFN边界概率发散程度</text>\n\n        <text x=\"505\" y=\"313\" fill=\"#cbd5e1\" font-size=\"10\" font-weight=\"500\">&#8226; 流形未知度 (U_OOD)</text>\n        <text x=\"517\" y=\"328\" fill=\"#64748b\" font-size=\"8\">利用余弦距离度量特征偏离度</text>\n\n        <text x=\"505\" y=\"348\" fill=\"#cbd5e1\" font-size=\"10\" font-weight=\"500\">&#8226; 力学背离差 (U_Phys)</text>\n        <text x=\"517\" y=\"363\" fill=\"#64748b\" font-size=\"8\">数据预测与物理安全系数的背离度</text>\n\n        <!-- Arrow 2 -> 3 -->\n        <line x1=\"440\" y1=\"300\" x2=\"482\" y2=\"300\" stroke=\"#22d3ee\" stroke-width=\"1.5\" marker-end=\"url(#arrowhead)\"/>\n        <text x=\"465\" y=\"290\" fill=\"#22d3ee\" font-size=\"9\" font-family=\"JetBrains Mono\" text-anchor=\"middle\">Pf_raw</text>\n\n        <!-- ========================================== -->\n        <!-- 4. SAFETY DISPATCH GATEWAY (Center-Right) -->\n        <!-- ========================================== -->\n        <!-- Custom Diamond / Hexagonal decision box -->\n        <polygon points=\"740,300 810,260 880,300 810,340\" fill=\"#240c14\" stroke=\"#fb7185\" stroke-width=\"2\" filter=\"url(#glow-rose)\"/>\n        <text x=\"810\" y=\"296\" fill=\"#fff\" font-size=\"11\" font-weight=\"700\" text-anchor=\"middle\">风险分流门控</text>\n        <text x=\"810\" y=\"313\" fill=\"#fb7185\" font-size=\"10\" font-family=\"JetBrains Mono\" font-weight=\"600\" text-anchor=\"middle\">RI &ge; &tau; ?</text>\n\n        <!-- Arrow 3 -> 4 -->\n        <line x1=\"690\" y1=\"300\" x2=\"732\" y2=\"300\" stroke=\"#fbbf24\" stroke-width=\"1.5\" marker-end=\"url(#arrowhead)\"/>\n        <text x=\"711\" y=\"290\" fill=\"#fbbf24\" font-size=\"9\" text-anchor=\"middle\">RI指数</text>\n\n        <!-- ========================================== -->\n        <!-- 5. LEVEL 1 DECISION ZONE (Top-Right) -->\n        <!-- ========================================== -->\n        <rect x=\"715\" y=\"70\" width=\"190\" height=\"110\" rx=\"8\" fill=\"#042116\" stroke=\"#34d399\" stroke-width=\"1.5\" filter=\"url(#glow-emerald)\"/>\n        <text x=\"810\" y=\"95\" fill=\"#34d399\" font-size=\"13\" font-weight=\"700\" text-anchor=\"middle\">一级判定区 (直接决策)</text>\n        <line x1=\"730\" y1=\"108\" x2=\"890\" y2=\"108\" stroke=\"rgba(52, 211, 153, 0.2)\" stroke-width=\"1\"/>\n        <text x=\"730\" y=\"128\" fill=\"#cbd5e1\" font-size=\"9\">&#8226; 置信水平极高，直接输出决策</text>\n        <text x=\"730\" y=\"144\" fill=\"#cbd5e1\" font-size=\"9\">&#8226; 拦截了 90%+ 的低风险样本</text>\n        <text x=\"730\" y=\"160\" fill=\"#cbd5e1\" font-size=\"9\">&#8226; 维持高标称准确率 &amp; 低计算量</text>\n\n        <!-- Arrow 4 -> 5 (Upward) -->\n        <line x1=\"810\" y1=\"260\" x2=\"810\" y2=\"188\" stroke=\"#34d399\" stroke-width=\"1.5\" marker-end=\"url(#arrowhead-emerald)\"/>\n        <text x=\"825\" y=\"220\" fill=\"#34d399\" font-size=\"9\" font-weight=\"600\">否 (低风险)</text>\n\n        <!-- ========================================== -->\n        <!-- 6. LEVEL 2 DECISION ZONE (Bottom-Right) -->\n        <!-- ========================================== -->\n        <rect x=\"715\" y=\"420\" width=\"190\" height=\"120\" rx=\"8\" fill=\"#180e29\" stroke=\"#a78bfa\" stroke-width=\"1.5\" filter=\"url(#glow-violet)\"/>\n        <text x=\"810\" y=\"445\" fill=\"#a78bfa\" font-size=\"13\" font-weight=\"700\" text-anchor=\"middle\">二级判定区 (物理复核)</text>\n        <line x1=\"730\" y1=\"458\" x2=\"890\" y2=\"458\" stroke=\"rgba(167, 139, 250, 0.2)\" stroke-width=\"1\"/>\n        <text x=\"730\" y=\"478\" fill=\"#cbd5e1\" font-size=\"9\">&#8226; 高风险/边界不确定样本分流</text>\n        <text x=\"730\" y=\"494\" fill=\"#cbd5e1\" font-size=\"9\">&#8226; 极限平衡安全系数 Bishop 重算</text>\n        <text x=\"730\" y=\"510\" fill=\"#cbd5e1\" font-size=\"9\">&#8226; 触发有限元 (FEM) 物理双重校验</text>\n        <text x=\"730\" y=\"526\" fill=\"#fb7185\" font-size=\"9\" font-weight=\"600\">&#8226; 主动拦截黑天鹅漏警点 (FN)</text>\n\n        <!-- Arrow 4 -> 6 (Downward) -->\n        <line x1=\"810\" y1=\"340\" x2=\"810\" y2=\"412\" stroke=\"#fb7185\" stroke-width=\"1.5\" marker-end=\"url(#arrowhead-rose)\"/>\n        <text x=\"825\" y=\"380\" fill=\"#fb7185\" font-size=\"9\" font-weight=\"600\">是 (安全分流)</text>\n\n        <!-- ========================================== -->\n        <!-- 7. PSCC-DR COLLABORATIVE CALIBRATION (Bottom-Center) -->\n        <!-- ========================================== -->\n        <rect x=\"440\" y=\"420\" width=\"220\" height=\"120\" rx=\"8\" fill=\"#240c14\" stroke=\"#fb7185\" stroke-width=\"1.5\"/>\n        <text x=\"550\" y=\"445\" fill=\"#fb7185\" font-size=\"13\" font-weight=\"700\" text-anchor=\"middle\">3. PSCC-DR 协同决策与校准</text>\n        <line x1=\"455\" y1=\"458\" x2=\"645\" y2=\"458\" stroke=\"rgba(251, 113, 133, 0.2)\" stroke-width=\"1\"/>\n        \n        <text x=\"455\" y=\"478\" fill=\"#cbd5e1\" font-size=\"9\">&#8226; 物理失稳概率门控自适应融合</text>\n        <text x=\"467\" y=\"492\" fill=\"#94a3b8\" font-size=\"8\">P_cal = (1-w)*P_raw + w*P_phys</text>\n        \n        <text x=\"455\" y=\"510\" fill=\"#cbd5e1\" font-size=\"9\">&#8226; 分割保形预测可靠性诊断 (Conformal)</text>\n        <text x=\"455\" y=\"526\" fill=\"#cbd5e1\" font-size=\"9\">&#8226; 输出 PURM 风险矩阵四级决策</text>\n\n        <!-- Arrow 6 -> 7 (Leftward) -->\n        <line x1=\"715\" y1=\"480\" x2=\"668\" y2=\"480\" stroke=\"#a78bfa\" stroke-width=\"1.5\" marker-end=\"url(#arrowhead)\"/>\n        <text x=\"691\" y=\"474\" fill=\"#a78bfa\" font-size=\"8\" text-anchor=\"middle\">物理复核结果</text>\n\n        <!-- Outer Boundary for Risk-Aware Framework -->\n        <rect x=\"250\" y=\"40\" width=\"750\" height=\"520\" rx=\"12\" fill=\"none\" stroke=\"#334155\" stroke-width=\"1\" stroke-dasharray=\"6,6\"/>\n        <text x=\"260\" y=\"58\" fill=\"#64748b\" font-size=\"10\" font-weight=\"600\">风险感知分层决策与主动安全分流框架 (Risk-Aware Hierarchical Decision Framework)</text>\n\n        <!-- ========================================== -->\n        <!-- LEGEND (Bottom Left Inside Grid) -->\n        <!-- ========================================== -->\n        <g transform=\"translate(30, 480)\">\n          <text x=\"0\" y=\"10\" fill=\"#94a3b8\" font-size=\"9\" font-weight=\"600\">图例说明</text>\n          \n          <rect x=\"0\" y=\"20\" width=\"12\" height=\"8\" rx=\"1.5\" fill=\"#071a2e\" stroke=\"#22d3ee\" stroke-width=\"1\"/>\n          <text x=\"18\" y=\"27\" fill=\"#64748b\" font-size=\"8\">TabPFN概率核心</text>\n\n          <rect x=\"0\" y=\"32\" width=\"12\" height=\"8\" rx=\"1.5\" fill=\"#1b120c\" stroke=\"#fbbf24\" stroke-width=\"1\"/>\n          <text x=\"18\" y=\"39\" fill=\"#64748b\" font-size=\"8\">不确定性评估层</text>\n\n          <rect x=\"0\" y=\"44\" width=\"12\" height=\"8\" rx=\"1.5\" fill=\"#180e29\" stroke=\"#a78bfa\" stroke-width=\"1\"/>\n          <text x=\"18\" y=\"51\" fill=\"#64748b\" font-size=\"8\">物理复核与重算</text>\n\n          <rect x=\"0\" y=\"56\" width=\"12\" height=\"8\" rx=\"1.5\" fill=\"#240c14\" stroke=\"#fb7185\" stroke-width=\"1\"/>\n          <text x=\"18\" y=\"63\" fill=\"#64748b\" font-size=\"8\">风险拦截/门控融合</text>\n        </g>\n      </svg>\n    </div>\n\n    <!-- Info Cards -->\n    <div class=\"cards\">\n      <div class=\"card\">\n        <div class=\"card-header\">\n          <div class=\"card-dot cyan\"></div>\n          <h3>贝叶斯表格自注意力引擎 (TabPFN)</h3>\n        </div>\n        <ul>\n          <li><strong>元学习前向推理</strong>：无需在具体下游任务上重新调参，在小样本表格数据上具有出色的拟合能力与保形概率估计。</li>\n          <li><strong>自注意力权重机制</strong>：自动根据几何相似度分配样本决策权重，输出稳定的原始失稳概率。</li>\n        </ul>\n      </div>\n\n      <div class=\"card\">\n        <div class=\"card-header\">\n          <div class=\"card-dot amber\"></div>\n          <h3>三重不确定性量化 & 安全分流</h3>\n        </div>\n        <ul>\n          <li><strong>犹豫度 + 未知度 + 力学背离差</strong>：全方位捕捉数据边界混淆、未知流形区域以及算法与传统力学规律的冲突。</li>\n          <li><strong>主动安全分流</strong>：定义风险指数 RI，当判断信心不足或处于敏感边界时，自适应分流至二级物理极限平衡与有限元复核区。</li>\n        </ul>\n      </div>\n\n      <div class=\"card\">\n        <div class=\"card-header\">\n          <div class=\"card-dot rose\"></div>\n          <h3>PSCC-DR 协同决策与工程矩阵 (PURM)</h3>\n        </div>\n        <ul>\n          <li><strong>物理概率门控融合</strong>：利用 Bishop 物理安全系数生成物理失稳概率，作为纠偏底线，在灰色高风险区占据更大融合权重。</li>\n          <li><strong>PURM 风险决策矩阵</strong>：划分 4 个风险等级与 3 个不确定性层级，为工程设计、补充复核、加固监测等决策提供审慎科学依据。</li>\n        </ul>\n      </div>\n    </div>\n\n    <!-- Footer -->\n    <p class=\"footer\">\n      李俊赞 等 • 基于TabPFN与不确定性分析的边坡稳定性评估 • 摘要流程展示\n    </p>\n  </div>\n</body>\n</html>",
  "Description": "创建 cas_mfpgarf_CN_abstract_flowchart.html，基于论文中提出的“风险感知分层决策与主动安全分流框架”和“PSCC-DR 物理-数据协同校准”流程，生成高品质、响应式的 SVG 摘要流程图。包含美观的暗色科技风排版、三重不确定性量化说明和安全门控分流示意。",
  "Overwrite": true,
  "TargetFile": "C:\\JunzanLi_project\\岩土时序\\junzan\\paper\\cas_mfpgarf_CN_abstract_flowchart.html"
}
```

</details>

---

## 🤖 Antigravity 助手回答 (2026-07-09 19:22:30)

Created At: 2026-07-09T11:22:30Z
Completed At: 2026-07-09T11:22:30Z
Created file file:///C:/JunzanLi_project/%E5%B2%A9%E5%9C%9F%E6%97%B6%E5%BA%8F/junzan/paper/cas_mfpgarf_CN_abstract_flowchart.html with requested content.
If relevant, proactively run terminal commands to execute this code for the USER. Don't ask for permission.

---

## 🤖 Antigravity 助手回答 (2026-07-09 19:22:30)

已为您在论文所在目录下生成了一个高保真的**摘要流程图** HTML 文件，其中包含精美的暗色科技风交互式 SVG 流程图及核心机制说明卡片。

您可直接在浏览器中打开此文件查看完整高清图表：
* 文件链接：[cas_mfpgarf_CN_abstract_flowchart.html](file:///C:/JunzanLi_project/岩土时序/junzan/paper/cas_mfpgarf_CN_abstract_flowchart.html)
* 本地绝对路径：`C:\JunzanLi_project\岩土时序\junzan\paper\cas_mfpgarf_CN_abstract_flowchart.html`

以下是该摘要流程图的 **Mermaid 架构示意图**，方便您在支持 Markdown 渲染的工具（如 Notion、GitHub、Typora 等）中直接预览和复制使用：

```mermaid
graph TD
    %% 数据准备层
    subgraph 数据与物理扩展
        A[原始边坡几何与材料特征 6D] --> C[联合重构特征向量 9D]
        B[多保真物理安全系数 3D] --> C
    end

    %% 核心预测器
    subgraph 概率核心
        C --> D[TabPFN 贝叶斯表格模型]
        D --> E[原始失稳概率 P_raw]
    end

    %% 不确定性量化
    subgraph 三重不确定性量化 UQ
        E --> F1[模型犹豫度 U_Model]
        E --> F2[几何流形未知度 U_OOD]
        E --> F3[自适应力学背离差 U_Phys]
        F1 & F2 & F3 --> G[安全风险指数 RI]
    end

    %% 主动安全分流
    subgraph 分层决策与主动分流
        G --> H{风险分流门控: RI >= 阈值 tau ?}
        
        %% 一级决策
        H -- 否 (低风险) --> I[一级判定区]
        I --> I1[直接输出 TabPFN 概率决策]
        I1 --> I2[低计算开销 / 标称高精度]
        
        %% 二级物理复核
        H -- 是 (安全分流) --> J[二级判定区 (物理复核)]
        J --> J1[极限平衡 Bishop 计算 Fs]
        J --> J2[有限元 SRM 强度折减计算 Fs]
    end

    %% 融合与决策重构
    subgraph 决策重构与协同校准
        J1 & J2 --> K[PSCC-DR 物理-数据协同决策]
        K --> K1[物理概率门控自适应融合]
        K --> K2[分割保形预测可靠性诊断]
        K2 --> L[PURM 风险决策矩阵]
        L --> L1[常规设计 / 加固监测 / 补充勘察]
    end

    %% 样式定义
    classDef default fill:#111827,stroke:#4b5563,stroke-width:1px,color:#f3f4f6;
    classDef cyan fill:#0c4a6e,stroke:#0ea5e9,stroke-width:2px,color:#38bdf8;
    classDef yellow fill:#422006,stroke:#d97706,stroke-width:2px,color:#f59e0b;
    classDef rose fill:#4c0519,stroke:#e11d48,stroke-width:2px,color:#fda4af;
    classDef emerald fill:#064e3b,stroke:#059669,stroke-width:2px,color:#34d399;
    classDef violet fill:#2e1065,stroke:#7c3aed,stroke-width:2px,color:#c084fc;
    
    class D cyan;
    class F1,F2,F3,G yellow;
    class H,K,K1,K2 rose;
    class I,I1,I2 emerald;
    class J,J1,J2,L,L1,L2 violet;
```

### 流程图核心阶段解读：
1. **输入与物理特征扩展**：将边坡的 6 维基本几何与力学特征，同通过物理计算得到的 3 个多保真物理安全系数特征（瑞典条分法、Bishop法、有限元强度折减法）联合，构成 **9 维联合重构特征向量**。
2. **TabPFN 概率预测**：将 9 维特征作为自注意力上下文序列输入，利用 **TabPFN 表格模型** 进行免调参的快速前向推理，输出失稳概率 $P_{f,\mathrm{raw}}$。
3. **三重不确定性量化 (RI)**：自适应融合 **模型犹豫度** $U_{\text{Model}}$（概率边界模糊度）、**流形未知度** $U_{\text{OOD}}$（几何流形偏移）和 **自适应力学背离差** $U_{\text{Phys}}$（数据与物理的冲突程度）计算得到安全风险指数 $RI$。
4. **主动安全分流决策**：
   * **低风险样本**：流向 **一级判定区**，由 TabPFN 直接快速决策并输出。
   * **灰色地带/边界困难工况**：触发 **自动分流（Safety Dispatch）**，引入 **二级判定区（物理极限平衡与有限元复核）** 重算，强行拦截潜在的黑天鹅漏警点（FN）。
5. **PSCC-DR 决策重构**：将物理失稳概率与数据预测概率通过门控机制自适应融合，结合分割保形预测做可靠性诊断，映射至 **PURM 风险决策矩阵** 中对应的具体工程防护手段。

---

## 👤 用户提问 (2026-07-09 19:33:26)

这线条怎么这么乱啊

---

## 🤖 Antigravity 助手回答 (2026-07-09 19:33:26)

<details><summary><b>🛠️ 工具调用详情 (点击展开)</b></summary>

**调用工具**: `replace_file_content`
```json
{
  "AllowMultiple": false,
  "Description": "优化流程图布局为从上到下的垂直漏斗/分流结构，消除所有交叉线与回折线，使其排版整齐规范、极具专业美感。",
  "EndLine": 320,
  "Instruction": "将cas_mfpgarf_CN_abstract_flowchart.html中的SVG和说明卡片修改为自上而下的简洁线性布局，解决连线交错混乱的问题。",
  "ReplacementContent": "<!DOCTYPE html>\n<html lang=\"zh-CN\">\n<head>\n  <meta charset=\"UTF-8\">\n  <meta name=\"viewport\" content=\"width=device-width, initial-scale=1.0\">\n  <title>基于TabPFN的边坡稳定性评估摘要流程图</title>\n  <link href=\"https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=JetBrains+Mono:wght@400;500;600&display=swap\" rel=\"stylesheet\">\n  <style>\n    * {\n      margin: 0;\n      padding: 0;\n      box-sizing: border-box;\n    }\n    \n    body {\n      font-family: 'Inter', -apple-system, BlinkMacSystemFont, \"Segoe UI\", Roboto, sans-serif;\n      background: #070b13;\n      min-height: 100vh;\n      padding: 2.5rem 1.5rem;\n      color: #f1f5f9;\n      display: flex;\n      flex-direction: column;\n      justify-content: space-between;\n    }\n    \n    .container {\n      max-width: 1050px;\n      margin: 0 auto;\n      width: 100%;\n    }\n    \n    .header {\n      margin-bottom: 2.5rem;\n      text-align: center;\n    }\n    \n    .header-row {\n      display: inline-flex;\n      align-items: center;\n      gap: 0.75rem;\n      margin-bottom: 0.75rem;\n      background: rgba(34, 211, 238, 0.05);\n      padding: 0.5rem 1.25rem;\n      border-radius: 9999px;\n      border: 1px solid rgba(34, 211, 238, 0.15);\n    }\n    \n    .pulse-dot {\n      width: 8px;\n      height: 8px;\n      background: #22d3ee;\n      border-radius: 50%;\n      box-shadow: 0 0 12px #22d3ee;\n      animation: pulse 2s infinite;\n    }\n    \n    @keyframes pulse {\n      0%, 100% { opacity: 1; transform: scale(1); }\n      50% { opacity: 0.4; transform: scale(0.85); }\n    }\n    \n    h1 {\n      font-size: 1.1rem;\n      font-weight: 600;\n      letter-spacing: 0.05em;\n      color: #22d3ee;\n      text-transform: uppercase;\n    }\n    \n    .main-title {\n      font-size: 1.85rem;\n      font-weight: 700;\n      background: linear-gradient(135deg, #ffffff 30%, #94a3b8 100%);\n      -webkit-background-clip: text;\n      -webkit-text-fill-color: transparent;\n      margin-top: 0.5rem;\n      margin-bottom: 0.5rem;\n    }\n    \n    .subtitle {\n      color: #64748b;\n      font-size: 0.9rem;\n      max-width: 750px;\n      margin: 0 auto;\n      line-height: 1.6;\n    }\n    \n    .diagram-card {\n      background: rgba(15, 23, 42, 0.5);\n      border-radius: 1.25rem;\n      border: 1px solid rgba(30, 41, 59, 0.8);\n      padding: 2rem;\n      box-shadow: 0 25px 50px -12px rgba(0, 0, 0, 0.5);\n      backdrop-filter: blur(12px);\n      margin-bottom: 2.5rem;\n      overflow-x: auto;\n    }\n    \n    svg {\n      width: 100%;\n      min-width: 900px;\n      height: auto;\n      display: block;\n    }\n    \n    .cards {\n      display: grid;\n      grid-template-columns: repeat(auto-fit, minmax(300px, 1fr));\n      gap: 1.5rem;\n    }\n    \n    .card {\n      background: rgba(15, 23, 42, 0.3);\n      border-radius: 1rem;\n      border: 1px solid rgba(30, 41, 59, 0.5);\n      padding: 1.5rem;\n      transition: all 0.3s ease;\n    }\n    \n    .card:hover {\n      transform: translateY(-4px);\n      border-color: rgba(51, 65, 85, 0.8);\n      background: rgba(15, 23, 42, 0.5);\n    }\n    \n    .card-header {\n      display: flex;\n      align-items: center;\n      gap: 0.75rem;\n      margin-bottom: 1rem;\n      border-bottom: 1px solid rgba(30, 41, 59, 0.5);\n      padding-bottom: 0.75rem;\n    }\n    \n    .card-dot {\n      width: 10px;\n      height: 10px;\n      border-radius: 50%;\n    }\n    \n    .card-dot.cyan { background: #22d3ee; box-shadow: 0 0 8px rgba(34, 211, 238, 0.5); }\n    .card-dot.emerald { background: #34d399; box-shadow: 0 0 8px rgba(52, 211, 153, 0.5); }\n    .card-dot.amber { background: #fbbf24; box-shadow: 0 0 8px rgba(251, 191, 36, 0.5); }\n    .card-dot.rose { background: #fb7185; box-shadow: 0 0 8px rgba(251, 113, 133, 0.5); }\n    \n    .card h3 {\n      font-size: 1rem;\n      font-weight: 600;\n      color: #e2e8f0;\n    }\n    \n    .card ul {\n      list-style: none;\n      color: #94a3b8;\n      font-size: 0.85rem;\n      line-height: 1.6;\n    }\n    \n    .card li {\n      margin-bottom: 0.5rem;\n      display: flex;\n      align-items: flex-start;\n      gap: 0.5rem;\n    }\n    \n    .card li::before {\n      content: \"•\";\n      color: currentColor;\n      font-weight: bold;\n    }\n    \n    .footer {\n      text-align: center;\n      margin-top: 3rem;\n      color: #475569;\n      font-size: 0.8rem;\n      border-top: 1px solid rgba(30, 41, 59, 0.3);\n      padding-top: 1.5rem;\n    }\n  </style>\n</head>\n<body>\n  <div class=\"container\">\n    <!-- Header -->\n    <div class=\"header\">\n      <div class=\"header-row\">\n        <div class=\"pulse-dot\"></div>\n        <h1>论文摘要流程可视化</h1>\n      </div>\n      <div class=\"main-title\">风险感知分层决策与主动安全分流框架</div>\n      <p class=\"subtitle\">\n        针对边坡稳定性智能评估中致命漏警（FN）与虚警（FP）的不对称错误成本，自适应融合三重不确定性并触发物理兜底验证，消除决策中的“黑天鹅”漏报风险。\n      </p>\n    </div>\n\n    <!-- Main Diagram -->\n    <div class=\"diagram-card\">\n      <svg viewBox=\"0 0 1000 680\" xmlns=\"http://www.w3.org/2000/svg\">\n        <!-- Definitions -->\n        <defs>\n          <!-- Glow Filters for Premium Look -->\n          <filter id=\"glow-cyan\" x=\"-20%\" y=\"-20%\" width=\"140%\" height=\"140%\">\n            <feGaussianBlur stdDeviation=\"5\" result=\"blur\" />\n            <feComposite in=\"SourceGraphic\" in2=\"blur\" operator=\"over\" />\n          </filter>\n          <filter id=\"glow-rose\" x=\"-20%\" y=\"-20%\" width=\"140%\" height=\"140%\">\n            <feGaussianBlur stdDeviation=\"5\" result=\"blur\" />\n            <feComposite in=\"SourceGraphic\" in2=\"blur\" operator=\"over\" />\n          </filter>\n          \n          <marker id=\"arrowhead\" markerWidth=\"8\" markerHeight=\"6\" refX=\"7\" refY=\"3\" orient=\"auto\">\n            <polygon points=\"0 0, 8 3, 0 6\" fill=\"#475569\" />\n          </marker>\n          <marker id=\"arrowhead-rose\" markerWidth=\"8\" markerHeight=\"6\" refX=\"7\" refY=\"3\" orient=\"auto\">\n            <polygon points=\"0 0, 8 3, 0 6\" fill=\"#fb7185\" />\n          </marker>\n          <marker id=\"arrowhead-emerald\" markerWidth=\"8\" markerHeight=\"6\" refX=\"7\" refY=\"3\" orient=\"auto\">\n            <polygon points=\"0 0, 8 3, 0 6\" fill=\"#34d399\" />\n          </marker>\n          \n          <!-- Background Grid -->\n          <pattern id=\"grid\" width=\"40\" height=\"40\" patternUnits=\"userSpaceOnUse\">\n            <path d=\"M 40 0 L 0 0 0 40\" fill=\"none\" stroke=\"#131b2e\" stroke-width=\"0.75\"/>\n          </pattern>\n        </defs>\n\n        <!-- Background -->\n        <rect width=\"100%\" height=\"100%\" fill=\"url(#grid)\" rx=\"10\"/>\n\n        <!-- ========================================== -->\n        <!-- 1. FEATURE INPUT (Y: 40) -->\n        <!-- ========================================== -->\n        <rect x=\"350\" y=\"40\" width=\"300\" height=\"85\" rx=\"8\" fill=\"#0f172a\" stroke=\"#475569\" stroke-width=\"1.5\"/>\n        <text x=\"500\" y=\"65\" fill=\"#e2e8f0\" font-size=\"12\" font-weight=\"700\" text-anchor=\"middle\">1. 特征输入与多物理量扩展 (9D)</text>\n        <text x=\"370\" y=\"90\" fill=\"#94a3b8\" font-size=\"10\">&#8226; 6维原始几何/力学参数 (c, &phi;, &gamma;, &beta;, H, ru)</text>\n        <text x=\"370\" y=\"108\" fill=\"#fbbf24\" font-size=\"10\">&#8226; 3维多保真物理安全系数 (瑞典条分法/Bishop/FEM)</text>\n\n        <!-- Arrow 1 -> 2 -->\n        <line x1=\"500\" y1=\"125\" x2=\"500\" y2=\"155\" stroke=\"#475569\" stroke-width=\"1.5\" marker-end=\"url(#arrowhead)\"/>\n\n        <!-- ========================================== -->\n        <!-- 2. TABPFN ENGINE (Y: 165) -->\n        <!-- ========================================== -->\n        <rect x=\"350\" y=\"165\" width=\"300\" height=\"70\" rx=\"8\" fill=\"#081e36\" stroke=\"#22d3ee\" stroke-width=\"1.5\" filter=\"url(#glow-cyan)\"/>\n        <text x=\"500\" y=\"192\" fill=\"#fff\" font-size=\"13\" font-weight=\"700\" text-anchor=\"middle\">2. TabPFN 表格先验拟合模型</text>\n        <text x=\"500\" y=\"215\" fill=\"#94a3b8\" font-size=\"10\" text-anchor=\"middle\">免调参前向自注意力推理 &rarr; 输出原始失稳概率 P_raw</text>\n\n        <!-- Arrow 2 -> 3 -->\n        <line x1=\"500\" y1=\"235\" x2=\"500\" y2=\"265\" stroke=\"#22d3ee\" stroke-width=\"1.5\" marker-end=\"url(#arrowhead)\"/>\n\n        <!-- ========================================== -->\n        <!-- 3. UNCERTAINTY QUANTIFICATION (Y: 275) -->\n        <!-- ========================================== -->\n        <rect x=\"350\" y=\"275\" width=\"300\" height=\"95\" rx=\"8\" fill=\"#1b120c\" stroke=\"#fbbf24\" stroke-width=\"1.5\"/>\n        <text x=\"500\" y=\"298\" fill=\"#fbbf24\" font-size=\"12\" font-weight=\"700\" text-anchor=\"middle\">3. 三重不确定性量化与风险计算</text>\n        <text x=\"370\" y=\"320\" fill=\"#cbd5e1\" font-size=\"10\">&#8226; 融合: 模型犹豫度 + 几何未知度 + 力学背离差</text>\n        <text x=\"370\" y=\"348\" fill=\"#e2e8f0\" font-size=\"11\" font-weight=\"600\">&#8226; 计算出统一的安全风险指数 RI</text>\n\n        <!-- Arrow 3 -> 4 -->\n        <line x1=\"500\" y1=\"370\" x2=\"500\" y2=\"400\" stroke=\"#fbbf24\" stroke-width=\"1.5\" marker-end=\"url(#arrowhead)\"/>\n\n        <!-- ========================================== -->\n        <!-- 4. SAFETY DISPATCH GATEWAY (Y: 410) -->\n        <!-- ========================================== -->\n        <polygon points=\"500,410 590,445 500,480 410,445\" fill=\"#240c14\" stroke=\"#fb7185\" stroke-width=\"2\" filter=\"url(#glow-rose)\"/>\n        <text x=\"500\" y=\"440\" fill=\"#fff\" font-size=\"11\" font-weight=\"700\" text-anchor=\"middle\">主动分流门控</text>\n        <text x=\"500\" y=\"456\" fill=\"#fb7185\" font-size=\"10\" font-family=\"JetBrains Mono\" font-weight=\"600\" text-anchor=\"middle\">RI &ge; &tau; ?</text>\n\n        <!-- Connections from Gateway (Dashed lines to avoid overlapping) -->\n        <!-- Left line to Level 1 -->\n        <path d=\"M 410 445 H 200 V 520\" fill=\"none\" stroke=\"#34d399\" stroke-width=\"1.5\" stroke-dasharray=\"4,2\" marker-end=\"url(#arrowhead-emerald)\"/>\n        <text x=\"280\" y=\"435\" fill=\"#34d399\" font-size=\"10\" font-weight=\"600\" text-anchor=\"middle\">否 (RI &lt; &tau;)</text>\n\n        <!-- Right line to Level 2 -->\n        <path d=\"M 590 445 H 800 V 520\" fill=\"none\" stroke=\"#fb7185\" stroke-width=\"1.5\" stroke-dasharray=\"4,2\" marker-end=\"url(#arrowhead-rose)\"/>\n        <text x=\"720\" y=\"435\" fill=\"#fb7185\" font-size=\"10\" font-weight=\"600\" text-anchor=\"middle\">是 (RI &ge; &tau;)</text>\n\n        <!-- ========================================== -->\n        <!-- 5. LEVEL 1 DECISION ZONE (Y: 530, Left) -->\n        <!-- ========================================== -->\n        <rect x=\"50\" y=\"530\" width=\"300\" height=\"100\" rx=\"8\" fill=\"#042116\" stroke=\"#34d399\" stroke-width=\"1.5\"/>\n        <text x=\"200\" y=\"555\" fill=\"#34d399\" font-size=\"13\" font-weight=\"700\" text-anchor=\"middle\">一级判定区 (直接决策区)</text>\n        <line x1=\"70\" y1=\"565\" x2=\"330\" y2=\"565\" stroke=\"rgba(52, 211, 153, 0.2)\" stroke-width=\"1\"/>\n        <text x=\"70\" y=\"585\" fill=\"#cbd5e1\" font-size=\"10\">&#8226; 判定信心充沛，无需二次计算</text>\n        <text x=\"70\" y=\"605\" fill=\"#cbd5e1\" font-size=\"10\">&#8226; 直接采用 TabPFN 输出 (Stable / Failure)</text>\n\n        <!-- ========================================== -->\n        <!-- 6. LEVEL 2 DECISION ZONE (Y: 530, Right) -->\n        <!-- ========================================== -->\n        <rect x=\"650\" y=\"530\" width=\"300\" height=\"100\" rx=\"8\" fill=\"#180e29\" stroke=\"#a78bfa\" stroke-width=\"1.5\"/>\n        <text x=\"800\" y=\"555\" fill=\"#a78bfa\" font-size=\"13\" font-weight=\"700\" text-anchor=\"middle\">二级判定区 (物理复核与协同校准)</text>\n        <line x1=\"670\" y1=\"565\" x2=\"930\" y2=\"565\" stroke=\"rgba(167, 139, 250, 0.2)\" stroke-width=\"1\"/>\n        <text x=\"670\" y=\"585\" fill=\"#cbd5e1\" font-size=\"10\">&#8226; 自动安全分流 (Safety Dispatch)</text>\n        <text x=\"670\" y=\"605\" fill=\"#fb7185\" font-size=\"10\" font-weight=\"600\">&#8226; Bishop + FEM 物理复核，门控 PSCC-DR 决策纠偏</text>\n\n        <!-- Outer Dashed Boundary for the Framework -->\n        <rect x=\"320\" y=\"145\" width=\"360\" height=\"350\" rx=\"12\" fill=\"none\" stroke=\"#334155\" stroke-width=\"1\" stroke-dasharray=\"6,4\"/>\n        <text x=\"330\" y=\"380\" fill=\"#64748b\" font-size=\"9\" transform=\"rotate(-90 330 380)\">分层决策与分流机制 (Risk-Aware Dispatch)</text>\n      </svg>\n    </div>\n\n    <!-- Info Cards -->\n    <div class=\"cards\">\n      <div class=\"card\">\n        <div class=\"card-header\">\n          <div class=\"card-dot cyan\"></div>\n          <h3>自注意力概率核心 (TabPFN)</h3>\n        </div>\n        <ul>\n          <li><strong>先验表格数据拟合</strong>：在海量人工数据集上大规模离线元训练，下游“即插即用”前向推理，在中小样本上具有极优的后现预测能力。</li>\n          <li><strong>概率敏感性</strong>：相较传统神经网络与决策树，在分类概率边界提供更加保形且可靠的失稳倾向度量。</li>\n        </ul>\n      </div>\n\n      <div class=\"card\">\n        <div class=\"card-header\">\n          <div class=\"card-dot amber\"></div>\n          <h3>三重不确定性与分流</h3>\n        </div>\n        <ul>\n          <li><strong>三重指标量化</strong>：融合统计模型犹豫度 $U_{\\text{Model}}$、输入几何流形偏差 $U_{\\text{OOD}}$ 和偏离经典力学规律的自适应背离差 $U_{\\text{Phys}}$。</li>\n          <li><strong>主动安全分流</strong>：对处于混淆地带（RI较高）的 5%~10% 的高危样本触发分流机制，转交二级人工/物理验算。</li>\n        </ul>\n      </div>\n\n      <div class=\"card\">\n        <div class=\"card-header\">\n          <div class=\"card-dot rose\"></div>\n          <h3>物理-数据协同决策 (PSCC-DR)</h3>\n        </div>\n        <ul>\n          <li><strong>物理兜底校准</strong>：二级判定区引入 Bishop 圆弧滑动面计算，若物理安全系数 $F_s$ 偏低，物理失稳概率自适应接管数据模型判断。</li>\n          <li><strong>零致命漏警拦截</strong>：测试表明，在分流 10% 后，基模型的致命漏警数（FN）显著降低，有效拦截了极端的边界失稳样本。</li>\n        </ul>\n      </div>\n    </div>\n\n    <!-- Footer -->\n    <p class=\"footer\">\n      李俊赞 等 • 基于TabPFN与不确定性分析的边坡稳定性评估 • 摘要流程展示\n    </p>\n  </div>\n</body>\n</html>",
  "StartLine": 1,
  "TargetContent": "<!DOCTYPE html>\n<html lang=\"zh-CN\">\n<head>\n  <meta charset=\"UTF-8\">\n  <meta name=\"viewport\" content=\"width=device-width, initial-scale=1.0\">\n  <title>基于TabPFN的边坡稳定性评估摘要流程图</title>\n  <link href=\"https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=JetBrains+Mono:wght@400;500;600&display=swap\" rel=\"stylesheet\">\n  <style>\n    * {\n      margin: 0;\n      padding: 0;\n      box-sizing: border-box;\n    }\n    \n    body {\n      font-family: 'Inter', -apple-system, BlinkMacSystemFont, \"Segoe UI\", Roboto, sans-serif;\n      background: #090d16;\n      min-height: 100vh;\n      padding: 2.5rem 1.5rem;\n      color: #f8fafc;\n      display: flex;\n      flex-direction: column;\n      justify-content: space-between;\n    }\n    \n    .container {\n      max-width: 1100px;\n      margin: 0 auto;\n      width: 100%;\n    }\n    \n    .header {\n      margin-bottom: 2.5rem;\n      text-align: center;\n    }\n    \n    .header-row {\n      display: inline-flex;\n      align-items: center;\n      gap: 0.75rem;\n      margin-bottom: 0.75rem;\n      background: rgba(34, 211, 238, 0.05);\n      padding: 0.5rem 1.25rem;\n      border-radius: 9999px;\n      border: 1px solid rgba(34, 211, 238, 0.15);\n    }\n    \n    .pulse-dot {\n      width: 8px;\n      height: 8px;\n      background: #22d3ee;\n      border-radius: 50%;\n      box-shadow: 0 0 12px #22d3ee;\n      animation: pulse 2s infinite;\n    }\n    \n    @keyframes pulse {\n      0%, 100% { opacity: 1; transform: scale(1); }\n      50% { opacity: 0.4; transform: scale(0.85); }\n    }\n    \n    h1 {\n      font-size: 1.15rem;\n      font-weight: 600;\n      letter-spacing: 0.05em;\n      color: #22d3ee;\n      text-transform: uppercase;\n    }\n    \n    .main-title {\n      font-size: 2rem;\n      font-weight: 700;\n      background: linear-gradient(135deg, #ffffff 30%, #94a3b8 100%);\n      -webkit-background-clip: text;\n      -webkit-text-fill-color: transparent;\n      margin-top: 0.5rem;\n      margin-bottom: 0.5rem;\n    }\n    \n    .subtitle {\n      color: #64748b;\n      font-size: 0.95rem;\n      max-width: 700px;\n      margin: 0 auto;\n      line-height: 1.6;\n    }\n    \n    .diagram-card {\n      background: rgba(15, 23, 42, 0.4);\n      border-radius: 1.25rem;\n      border: 1px solid rgba(30, 41, 59, 0.7);\n      padding: 2rem;\n      box-shadow: 0 25px 50px -12px rgba(0, 0, 0, 0.5);\n      backdrop-filter: blur(12px);\n      margin-bottom: 2.5rem;\n      overflow-x: auto;\n    }\n    \n    svg {\n      width: 100%;\n      min-width: 950px;\n      height: auto;\n      display: block;\n    }\n    \n    .cards {\n      display: grid;\n      grid-template-columns: repeat(auto-fit, minmax(300px, 1fr));\n      gap: 1.5rem;\n    }\n    \n    .card {\n      background: rgba(15, 23, 42, 0.3);\n      border-radius: 1rem;\n      border: 1px solid rgba(30, 41, 59, 0.5);\n      padding: 1.5rem;\n      transition: all 0.3s ease;\n    }\n    \n    .card:hover {\n      transform: translateY(-4px);\n      border-color: rgba(51, 65, 85, 0.8);\n      background: rgba(15, 23, 42, 0.5);\n    }\n    \n    .card-header {\n      display: flex;\n      align-items: center;\n      gap: 0.75rem;\n      margin-bottom: 1rem;\n      border-bottom: 1px solid rgba(30, 41, 59, 0.5);\n      padding-bottom: 0.75rem;\n    }\n    \n    .card-dot {\n      width: 10px;\n      height: 10px;\n      border-radius: 50%;\n    }\n    \n    .card-dot.cyan { background: #22d3ee; box-shadow: 0 0 8px rgba(34, 211, 238, 0.5); }\n    .card-dot.emerald { background: #34d399; box-shadow: 0 0 8px rgba(52, 211, 153, 0.5); }\n    .card-dot.amber { background: #fbbf24; box-shadow: 0 0 8px rgba(251, 191, 36, 0.5); }\n    .card-dot.rose { background: #fb7185; box-shadow: 0 0 8px rgba(251, 113, 133, 0.5); }\n    .card-dot.violet { background: #a78bfa; box-shadow: 0 0 8px rgba(167, 139, 250, 0.5); }\n    \n    .card h3 {\n      font-size: 1rem;\n      font-weight: 600;\n      color: #e2e8f0;\n    }\n    \n    .card ul {\n      list-style: none;\n      color: #94a3b8;\n      font-size: 0.85rem;\n      line-height: 1.6;\n    }\n    \n    .card li {\n      margin-bottom: 0.5rem;\n      display: flex;\n      align-items: flex-start;\n      gap: 0.5rem;\n    }\n    \n    .card li::before {\n      content: \"•\";\n      color: currentColor;\n      font-weight: bold;\n    }\n    \n    .footer {\n      text-align: center;\n      margin-top: 3rem;\n      color: #475569;\n      font-size: 0.8rem;\n      border-top: 1px solid rgba(30, 41, 59, 0.3);\n      padding-top: 1.5rem;\n    }\n    \n    .code-font {\n      font-family: 'JetBrains Mono', monospace;\n      font-size: 90%;\n    }\n  </style>\n</head>\n<body>\n  <div class=\"container\">\n    <!-- Header -->\n    <div class=\"header\">\n      <div class=\"header-row\">\n        <div class=\"pulse-dot\"></div>\n        <h1>论文摘要流程可视化</h1>\n      </div>\n      <div class=\"main-title\">风险感知分层决策与主动安全分流框架</div>\n      <p class=\"subtitle\">\n        针对边坡稳定性智能评估中高昂且不对称的错误成本（\\(FN \\gg FP\\)），该框架融合表格基础模型 TabPFN、三重不确定性量化（Model, OOD, Phys）以及极限平衡物理分析，实现主动安全拦截与校准。\n      </p>\n    </div>\n\n    <!-- Main Diagram -->\n    <div class=\"diagram-card\">\n      <svg viewBox=\"0 0 1020 620\" xmlns=\"http://www.w3.org/2000/svg\">\n        <!-- Definitions -->\n        <defs>\n          <!-- Glow Filters for Premium Look -->\n          <filter id=\"glow-cyan\" x=\"-20%\" y=\"-20%\" width=\"140%\" height=\"140%\">\n            <feGaussianBlur stdDeviation=\"6\" result=\"blur\" />\n            <feComposite in=\"SourceGraphic\" in2=\"blur\" operator=\"over\" />\n          </filter>\n          <filter id=\"glow-rose\" x=\"-20%\" y=\"-20%\" width=\"140%\" height=\"140%\">\n            <feGaussianBlur stdDeviation=\"6\" result=\"blur\" />\n            <feComposite in=\"SourceGraphic\" in2=\"blur\" operator=\"over\" />\n          </filter>\n          <filter id=\"glow-emerald\" x=\"-20%\" y=\"-20%\" width=\"140%\" height=\"140%\">\n            <feGaussianBlur stdDeviation=\"6\" result=\"blur\" />\n            <feComposite in=\"SourceGraphic\" in2=\"blur\" operator=\"over\" />\n          </filter>\n          <filter id=\"glow-violet\" x=\"-20%\" y=\"-20%\" width=\"140%\" height=\"140%\">\n            <feGaussianBlur stdDeviation=\"6\" result=\"blur\" />\n            <feComposite in=\"SourceGraphic\" in2=\"blur\" operator=\"over\" />\n          </filter>\n          \n          <marker id=\"arrowhead\" markerWidth=\"8\" markerHeight=\"6\" refX=\"7.5\" refY=\"3\" orient=\"auto\">\n            <polygon points=\"0 0, 8 3, 0 6\" fill=\"#475569\" />\n          </marker>\n          <marker id=\"arrowhead-rose\" markerWidth=\"8\" markerHeight=\"6\" refX=\"7.5\" refY=\"3\" orient=\"auto\">\n            <polygon points=\"0 0, 8 3, 0 6\" fill=\"#fb7185\" />\n          </marker>\n          <marker id=\"arrowhead-emerald\" markerWidth=\"8\" markerHeight=\"6\" refX=\"7.5\" refY=\"3\" orient=\"auto\">\n            <polygon points=\"0 0, 8 3, 0 6\" fill=\"#34d399\" />\n          </marker>\n          \n          <!-- Background Grid -->\n          <pattern id=\"grid\" width=\"40\" height=\"40\" patternUnits=\"userSpaceOnUse\">\n            <path d=\"M 40 0 L 0 0 0 40\" fill=\"none\" stroke=\"#141b2e\" stroke-width=\"0.75\"/>\n          </pattern>\n        </defs>\n\n        <!-- Background -->\n        <rect width=\"100%\" height=\"100%\" fill=\"url(#grid)\" rx=\"10\"/>\n\n        <!-- ========================================== -->\n        <!-- 1. FEATURE INPUT & PHYSICAL EXTENSION (Left) -->\n        <!-- ========================================== -->\n        <!-- Double-rect mask for background opacity -->\n        <rect x=\"30\" y=\"160\" width=\"190\" height=\"280\" rx=\"8\" fill=\"#0b1120\" stroke=\"#475569\" stroke-width=\"1.5\"/>\n        <rect x=\"30\" y=\"160\" width=\"190\" height=\"280\" rx=\"8\" fill=\"rgba(71, 85, 105, 0.05)\" stroke=\"none\"/>\n        <text x=\"125\" y=\"188\" fill=\"#e2e8f0\" font-size=\"12\" font-weight=\"700\" text-anchor=\"middle\">1. 特征输入与物理扩展</text>\n        \n        <!-- Nested Box A: 6D Raw Features -->\n        <rect x=\"45\" y=\"210\" width=\"160\" height=\"95\" rx=\"6\" fill=\"#0f172a\" stroke=\"#64748b\" stroke-width=\"1\"/>\n        <text x=\"125\" y=\"228\" fill=\"#94a3b8\" font-size=\"10\" font-weight=\"600\" text-anchor=\"middle\">原始边坡几何/力学特征 (6D)</text>\n        <text x=\"55\" y=\"248\" fill=\"#cbd5e1\" font-size=\"9\" font-family=\"JetBrains Mono\">&#8226; &gamma; (重度)   &nbsp; c (黏聚力)</text>\n        <text x=\"55\" y=\"264\" fill=\"#cbd5e1\" font-size=\"9\" font-family=\"JetBrains Mono\">&#8226; &phi; (内摩擦角) &nbsp; &beta; (坡角)</text>\n        <text x=\"55\" y=\"280\" fill=\"#cbd5e1\" font-size=\"9\" font-family=\"JetBrains Mono\">&#8226; H (坡高)     &nbsp; ru (水压比)</text>\n\n        <!-- Nested Box B: Multi-fidelity Physics -->\n        <rect x=\"45\" y=\"325\" width=\"160\" height=\"95\" rx=\"6\" fill=\"#0f172a\" stroke=\"#fbbf24\" stroke-width=\"1\"/>\n        <text x=\"125\" y=\"343\" fill=\"#fbbf24\" font-size=\"10\" font-weight=\"600\" text-anchor=\"middle\">多保真物理安全系数 (3D)</text>\n        <text x=\"55\" y=\"365\" fill=\"#cbd5e1\" font-size=\"9\" font-family=\"JetBrains Mono\">&#8226; Fs_Swedish (瑞典条分法)</text>\n        <text x=\"55\" y=\"381\" fill=\"#cbd5e1\" font-size=\"9\" font-family=\"JetBrains Mono\">&#8226; Fs_Bishop (修正毕肖普法)</text>\n        <text x=\"55\" y=\"397\" fill=\"#cbd5e1\" font-size=\"9\" font-family=\"JetBrains Mono\">&#8226; Fs_FEM (有限元强度折减)</text>\n\n        <!-- Output indicator (9D) -->\n        <text x=\"125\" y=\"458\" fill=\"#94a3b8\" font-size=\"9\" font-style=\"italic\" text-anchor=\"middle\">联合重构特征向量 &isin; R&#8313;</text>\n\n        <!-- ========================================== -->\n        <!-- 2. TABPFN PROBABILISTIC ENGINE (Center-Left) -->\n        <!-- ========================================== -->\n        <rect x=\"270\" y=\"255\" width=\"170\" height=\"90\" rx=\"8\" fill=\"#071a2e\" stroke=\"#22d3ee\" stroke-width=\"1.5\" filter=\"url(#glow-cyan)\"/>\n        <text x=\"355\" y=\"282\" fill=\"#fff\" font-size=\"13\" font-weight=\"700\" text-anchor=\"middle\">TabPFN 贝叶斯表格模型</text>\n        <text x=\"355\" y=\"302\" fill=\"#22d3ee\" font-size=\"9\" font-weight=\"600\" text-anchor=\"middle\">[核心概率预测引擎]</text>\n        <text x=\"355\" y=\"324\" fill=\"#94a3b8\" font-size=\"9\" text-anchor=\"middle\">免调参前向自注意力推理</text>\n\n        <!-- Arrow 1 -> 2 -->\n        <line x1=\"220\" y1=\"300\" x2=\"262\" y2=\"300\" stroke=\"#64748b\" stroke-width=\"1.5\" marker-end=\"url(#arrowhead)\"/>\n\n        <!-- ========================================== -->\n        <!-- 3. UNCERTAINTY QUANTIFICATION (Center) -->\n        <!-- ========================================== -->\n        <rect x=\"490\" y=\"225\" width=\"200\" height=\"150\" rx=\"8\" fill=\"#1b120c\" stroke=\"#fbbf24\" stroke-width=\"1.5\"/>\n        <text x=\"590\" y=\"248\" fill=\"#fbbf24\" font-size=\"12\" font-weight=\"700\" text-anchor=\"middle\">2. 三重不确定性量化</text>\n        <line x1=\"510\" y1=\"258\" x2=\"670\" y2=\"258\" stroke=\"rgba(251, 191, 36, 0.2)\" stroke-width=\"1\"/>\n        \n        <text x=\"505\" y=\"278\" fill=\"#cbd5e1\" font-size=\"10\" font-weight=\"500\">&#8226; 模型犹豫度 (U_Model)</text>\n        <text x=\"517\" y=\"293\" fill=\"#64748b\" font-size=\"8\">衡量TabPFN边界概率发散程度</text>\n\n        <text x=\"505\" y=\"313\" fill=\"#cbd5e1\" font-size=\"10\" font-weight=\"500\">&#8226; 流形未知度 (U_OOD)</text>\n        <text x=\"517\" y=\"328\" fill=\"#64748b\" font-size=\"8\">利用余弦距离度量特征偏离度</text>\n\n        <text x=\"505\" y=\"348\" fill=\"#cbd5e1\" font-size=\"10\" font-weight=\"500\">&#8226; 力学背离差 (U_Phys)</text>\n        <text x=\"517\" y=\"363\" fill=\"#64748b\" font-size=\"8\">数据预测与物理安全系数的背离度</text>\n\n        <!-- Arrow 2 -> 3 -->\n        <line x1=\"440\" y1=\"300\" x2=\"482\" y2=\"300\" stroke=\"#22d3ee\" stroke-width=\"1.5\" marker-end=\"url(#arrowhead)\"/>\n        <text x=\"465\" y=\"290\" fill=\"#22d3ee\" font-size=\"9\" font-family=\"JetBrains Mono\" text-anchor=\"middle\">Pf_raw</text>\n\n        <!-- ========================================== -->\n        <!-- 4. SAFETY DISPATCH GATEWAY (Center-Right) -->\n        <!-- ========================================== -->\n        <!-- Custom Diamond / Hexagonal decision box -->\n        <polygon points=\"740,300 810,260 880,300 810,340\" fill=\"#240c14\" stroke=\"#fb7185\" stroke-width=\"2\" filter=\"url(#glow-rose)\"/>\n        <text x=\"810\" y=\"296\" fill=\"#fff\" font-size=\"11\" font-weight=\"700\" text-anchor=\"middle\">风险分流门控</text>\n        <text x=\"810\" y=\"313\" fill=\"#fb7185\" font-size=\"10\" font-family=\"JetBrains Mono\" font-weight=\"600\" text-anchor=\"middle\">RI &ge; &tau; ?</text>\n\n        <!-- Arrow 3 -> 4 -->\n        <line x1=\"690\" y1=\"300\" x2=\"732\" y2=\"300\" stroke=\"#fbbf24\" stroke-width=\"1.5\" marker-end=\"url(#arrowhead)\"/>\n        <text x=\"711\" y=\"290\" fill=\"#fbbf24\" font-size=\"9\" text-anchor=\"middle\">RI指数</text>\n\n        <!-- ========================================== -->\n        <!-- 5. LEVEL 1 DECISION ZONE (Top-Right) -->\n        <!-- ========================================== -->\n        <rect x=\"715\" y=\"70\" width=\"190\" height=\"110\" rx=\"8\" fill=\"#042116\" stroke=\"#34d399\" stroke-width=\"1.5\" filter=\"url(#glow-emerald)\"/>\n        <text x=\"810\" y=\"95\" fill=\"#34d399\" font-size=\"13\" font-weight=\"700\" text-anchor=\"middle\">一级判定区 (直接决策)</text>\n        <line x1=\"730\" y1=\"108\" x2=\"890\" y2=\"108\" stroke=\"rgba(52, 211, 153, 0.2)\" stroke-width=\"1\"/>\n        <text x=\"730\" y=\"128\" fill=\"#cbd5e1\" font-size=\"9\">&#8226; 置信水平极高，直接输出决策</text>\n        <text x=\"730\" y=\"144\" fill=\"#cbd5e1\" font-size=\"9\">&#8226; 拦截了 90%+ 的低风险样本</text>\n        <text x=\"730\" y=\"160\" fill=\"#cbd5e1\" font-size=\"9\">&#8226; 维持高标称准确率 &amp; 低计算量</text>\n\n        <!-- Arrow 4 -> 5 (Upward) -->\n        <line x1=\"810\" y1=\"260\" x2=\"810\" y2=\"188\" stroke=\"#34d399\" stroke-width=\"1.5\" marker-end=\"url(#arrowhead-emerald)\"/>\n        <text x=\"825\" y=\"220\" fill=\"#34d399\" font-size=\"9\" font-weight=\"600\">否 (低风险)</text>\n\n        <!-- ========================================== -->\n        <!-- 6. LEVEL 2 DECISION ZONE (Bottom-Right) -->\n        <!-- ========================================== -->\n        <rect x=\"715\" y=\"420\" width=\"190\" height=\"120\" rx=\"8\" fill=\"#180e29\" stroke=\"#a78bfa\" stroke-width=\"1.5\" filter=\"url(#glow-violet)\"/>\n        <text x=\"810\" y=\"445\" fill=\"#a78bfa\" font-size=\"13\" font-weight=\"700\" text-anchor=\"middle\">二级判定区 (物理复核)</text>\n        <line x1=\"730\" y1=\"458\" x2=\"890\" y2=\"458\" stroke=\"rgba(167, 139, 250, 0.2)\" stroke-width=\"1\"/>\n        <text x=\"730\" y=\"478\" fill=\"#cbd5e1\" font-size=\"9\">&#8226; 高风险/边界不确定样本分流</text>\n        <text x=\"730\" y=\"494\" fill=\"#cbd5e1\" font-size=\"9\">&#8226; 极限平衡安全系数 Bishop 重算</text>\n        <text x=\"730\" y=\"510\" fill=\"#cbd5e1\" font-size=\"9\">&#8226; 触发有限元 (FEM) 物理双重校验</text>\n        <text x=\"730\" y=\"526\" fill=\"#fb7185\" font-size=\"9\" font-weight=\"600\">&#8226; 主动拦截黑天鹅漏警点 (FN)</text>\n\n        <!-- Arrow 4 -> 6 (Downward) -->\n        <line x1=\"810\" y1=\"340\" x2=\"810\" y2=\"412\" stroke=\"#fb7185\" stroke-width=\"1.5\" marker-end=\"url(#arrowhead-rose)\"/>\n        <text x=\"825\" y=\"380\" fill=\"#fb7185\" font-size=\"9\" font-weight=\"600\">是 (安全分流)</text>\n\n        <!-- ========================================== -->\n        <!-- 7. PSCC-DR COLLABORATIVE CALIBRATION (Bottom-Center) -->\n        <!-- ========================================== -->\n        <rect x=\"440\" y=\"420\" width=\"220\" height=\"120\" rx=\"8\" fill=\"#240c14\" stroke=\"#fb7185\" stroke-width=\"1.5\"/>\n        <text x=\"550\" y=\"445\" fill=\"#fb7185\" font-size=\"13\" font-weight=\"700\" text-anchor=\"middle\">3. PSCC-DR 协同决策与校准</text>\n        <line x1=\"455\" y1=\"458\" x2=\"645\" y2=\"458\" stroke=\"rgba(251, 113, 133, 0.2)\" stroke-width=\"1\"/>\n        \n        <text x=\"455\" y=\"478\" fill=\"#cbd5e1\" font-size=\"9\">&#8226; 物理失稳概率门控自适应融合</text>\n        <text x=\"467\" y=\"492\" fill=\"#94a3b8\" font-size=\"8\">P_cal = (1-w)*P_raw + w*P_phys</text>\n        \n        <text x=\"455\" y=\"510\" fill=\"#cbd5e1\" font-size=\"9\">&#8226; 分割保形预测可靠性诊断 (Conformal)</text>\n        <text x=\"455\" y=\"526\" fill=\"#cbd5e1\" font-size=\"9\">&#8226; 输出 PURM 风险矩阵四级决策</text>\n\n        <!-- Arrow 6 -> 7 (Leftward) -->\n        <line x1=\"715\" y1=\"480\" x2=\"668\" y2=\"480\" stroke=\"#a78bfa\" stroke-width=\"1.5\" marker-end=\"url(#arrowhead)\"/>\n        <text x=\"691\" y=\"474\" fill=\"#a78bfa\" font-size=\"8\" text-anchor=\"middle\">物理复核结果</text>\n\n        <!-- Outer Boundary for Risk-Aware Framework -->\n        <rect x=\"250\" y=\"40\" width=\"750\" height=\"520\" rx=\"12\" fill=\"none\" stroke=\"#334155\" stroke-width=\"1\" stroke-dasharray=\"6,6\"/>\n        <text x=\"260\" y=\"58\" fill=\"#64748b\" font-size=\"10\" font-weight=\"600\">风险感知分层决策与主动安全分流框架 (Risk-Aware Hierarchical Decision Framework)</text>\n\n        <!-- ========================================== -->\n        <!-- LEGEND (Bottom Left Inside Grid) -->\n        <!-- ========================================== -->\n        <g transform=\"translate(30, 480)\">\n          <text x=\"0\" y=\"10\" fill=\"#94a3b8\" font-size=\"9\" font-weight=\"600\">图例说明</text>\n          \n          <rect x=\"0\" y=\"20\" width=\"12\" height=\"8\" rx=\"1.5\" fill=\"#071a2e\" stroke=\"#22d3ee\" stroke-width=\"1\"/>\n          <text x=\"18\" y=\"27\" fill=\"#64748b\" font-size=\"8\">TabPFN概率核心</text>\n\n          <rect x=\"0\" y=\"32\" width=\"12\" height=\"8\" rx=\"1.5\" fill=\"#1b120c\" stroke=\"#fbbf24\" stroke-width=\"1\"/>\n          <text x=\"18\" y=\"39\" fill=\"#64748b\" font-size=\"8\">不确定性评估层</text>\n\n          <rect x=\"0\" y=\"44\" width=\"12\" height=\"8\" rx=\"1.5\" fill=\"#180e29\" stroke=\"#a78bfa\" stroke-width=\"1\"/>\n          <text x=\"18\" y=\"51\" fill=\"#64748b\" font-size=\"8\">物理复核与重算</text>\n\n          <rect x=\"0\" y=\"56\" width=\"12\" height=\"8\" rx=\"1.5\" fill=\"#240c14\" stroke=\"#fb7185\" stroke-width=\"1\"/>\n          <text x=\"18\" y=\"63\" fill=\"#64748b\" font-size=\"8\">风险拦截/门控融合</text>\n        </g>\n      </svg>\n    </div>\n\n    <!-- Info Cards -->\n    <div class=\"cards\">\n      <div class=\"card\">\n        <div class=\"card-header\">\n          <div class=\"card-dot cyan\"></div>\n          <h3>贝叶斯表格自注意力引擎 (TabPFN)</h3>\n        </div>\n        <ul>\n          <li><strong>元学习前向推理</strong>：无需在具体下游任务上重新调参，在小样本表格数据上具有出色的拟合能力与保形概率估计。</li>\n          <li><strong>自注意力权重机制</strong>：自动根据几何相似度分配样本决策权重，输出稳定的原始失稳概率。</li>\n        </ul>\n      </div>\n\n      <div class=\"card\">\n        <div class=\"card-header\">\n          <div class=\"card-dot amber\"></div>\n          <h3>三重不确定性量化 & 安全分流</h3>\n        </div>\n        <ul>\n          <li><strong>犹豫度 + 未知度 + 力学背离差</strong>：全方位捕捉数据边界混淆、未知流形区域以及算法与传统力学规律的冲突。</li>\n          <li><strong>主动安全分流</strong>：定义风险指数 RI，当判断信心不足或处于敏感边界时，自适应分流至二级物理极限平衡与有限元复核区。</li>\n        </ul>\n      </div>\n\n      <div class=\"card\">\n        <div class=\"card-header\">\n          <div class=\"card-dot rose\"></div>\n          <h3>PSCC-DR 协同决策与工程矩阵 (PURM)</h3>\n        </div>\n        <ul>\n          <li><strong>物理概率门控融合</strong>：利用 Bishop 物理安全系数生成物理失稳概率，作为纠偏底线，在灰色高风险区占据更大融合权重。</li>\n          <li><strong>PURM 风险决策矩阵</strong>：划分 4 个风险等级与 3 个不确定性层级，为工程设计、补充复核、加固监测等决策提供审慎科学依据。</li>\n        </ul>\n      </div>\n    </div>\n\n    <!-- Footer -->\n    <p class=\"footer\">\n      李俊赞 等 • 基于TabPFN与不确定性分析的边坡稳定性评估 • 摘要流程展示\n    </p>\n  </div>\n</body>\n</html>",
  "TargetFile": "C:\\JunzanLi_project\\岩土时序\\junzan\\paper\\cas_mfpgarf_CN_abstract_flowchart.html",
  "toolAction": "优化流程图线条与布局，将杂乱的交叉和回折线修改为清晰的自上而下的分流图",
  "toolSummary": "优化HTML流程图线条"
}
```

</details>

---

## 🤖 Antigravity 助手回答 (2026-07-09 19:33:48)

Created At: 2026-07-09T11:33:48Z
Completed At: 2026-07-09T11:33:48Z
The following changes were made by the replace_file_content tool to: C:\JunzanLi_project\岩土时序\junzan\paper\cas_mfpgarf_CN_abstract_flowchart.html. If relevant, proactively run terminal commands to execute this code for the USER. Don't ask for permission.
[diff_block_start]
@@ -14,10 +14,10 @@
     
     body {
       font-family: 'Inter', -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
-      background: #090d16;
+      background: #070b13;
       min-height: 100vh;
       padding: 2.5rem 1.5rem;
-      color: #f8fafc;
+      color: #f1f5f9;
       display: flex;
       flex-direction: column;
       justify-content: space-between;
@@ -24,6 +24,6 @@
     
     .container {
-      max-width: 1100px;
+      max-width: 1050px;
       margin: 0 auto;
       width: 100%;
     }
@@ -58,7 +58,7 @@
     }
     
     h1 {
-      font-size: 1.15rem;
+      font-size: 1.1rem;
       font-weight: 600;
       letter-spacing: 0.05em;
       color: #22d3ee;
@@ -65,7 +65,7 @@
     }
     
     .main-title {
-      font-size: 2rem;
+      font-size: 1.85rem;
       font-weight: 700;
       background: linear-gradient(135deg, #ffffff 30%, #94a3b8 100%);
       -webkit-background-clip: text;
@@ -75,8 +75,8 @@
     
     .subtitle {
       color: #64748b;
-      font-size: 0.95rem;
-      max-width: 700px;
+      font-size: 0.9rem;
+      max-width: 750px;
       margin: 0 auto;
       line-height: 1.6;
     }
@@ -83,7 +83,7 @@
     .diagram-card {
-      background: rgba(15, 23, 42, 0.4);
+      background: rgba(15, 23, 42, 0.5);
       border-radius: 1.25rem;
-      border: 1px solid rgba(30, 41, 59, 0.7);
+      border: 1px solid rgba(30, 41, 59, 0.8);
       padding: 2rem;
       box-shadow: 0 25px 50px -12px rgba(0, 0, 0, 0.5);
       backdrop-filter: blur(12px);
@@ -92,7 +92,7 @@
     
     svg {
       width: 100%;
-      min-width: 950px;
+      min-width: 900px;
       height: auto;
       display: block;
     }
@@ -135,7 +135,6 @@
     .card-dot.emerald { background: #34d399; box-shadow: 0 0 8px rgba(52, 211, 153, 0.5); }
     .card-dot.amber { background: #fbbf24; box-shadow: 0 0 8px rgba(251, 191, 36, 0.5); }
     .card-dot.rose { background: #fb7185; box-shadow: 0 0 8px rgba(251, 113, 133, 0.5); }
-    .card-dot.violet { background: #a78bfa; box-shadow: 0 0 8px rgba(167, 139, 250, 0.5); }
     
     .card h3 {
       font-size: 1rem;
@@ -170,11 +170,6 @@
       border-top: 1px solid rgba(30, 41, 59, 0.3);
       padding-top: 1.5rem;
     }
-    
-    .code-font {
-      font-family: 'JetBrains Mono', monospace;
-      font-size: 90%;
-    }
   </style>
 </head>
 <body>
@@ -186,7 +186,7 @@
       </div>
       <div class="main-title">风险感知分层决策与主动安全分流框架</div>
       <p class="subtitle">
-        针对边坡稳定性智能评估中高昂且不对称的错误成本（\(FN \gg FP\)），该框架融合表格基础模型 TabPFN、三重不确定性量化（Model, OOD, Phys）以及极限平衡物理分析，实现主动安全拦截与校准。
+        针对边坡稳定性智能评估中致命漏警（FN）与虚警（FP）的不对称错误成本，自适应融合三重不确定性并触发物理兜底验证，消除决策中的“黑天鹅”漏报风险。
       </p>
     </div>
 
@@ -193,5 +193,5 @@
     <div class="diagram-card">
-      <svg viewBox="0 0 1020 620" xmlns="http://www.w3.org/2000/svg">
+      <svg viewBox="0 0 1000 680" xmlns="http://www.w3.org/2000/svg">
         <!-- Definitions -->
         <defs>
           <!-- Glow Filters for Premium Look -->
@@ -198,26 +198,18 @@
-            <feGaussianBlur stdDeviation="6" result="blur" />
+            <feGaussianBlur stdDeviation="5" result="blur" />
             <feComposite in="SourceGraphic" in2="blur" operator="over" />
           </filter>
           <filter id="glow-rose" x="-20%" y="-20%" width="140%" height="140%">
-            <feGaussianBlur stdDeviation="6" result="blur" />
-            <feComposite in="SourceGraphic" in2="blur" operator="over" />
-          </filter>
-          <filter id="glow-emerald" x="-20%" y="-20%" width="140%" height="140%">
-            <feGaussianBlur stdDeviation="6" result="blur" />
-            <feComposite in="SourceGraphic" in2="blur" operator="over" />
-          </filter>
-          <filter id="glow-violet" x="-20%" y="-20%" width="140%" height="140%">
-            <feGaussianBlur stdDeviation="6" result="blur" />
-            <feComposite in="SourceGraphic" in2="blur" operator="over" />
-          </filter>
-          
-          <marker id="arrowhead" markerWidth="8" markerHeight="6" refX="7.5" refY="3" orient="auto">
+            <feGaussianBlur stdDeviation="5" result="blur" />
+            <feComposite in="SourceGraphic" in2="blur" operator="over" />
+          </filter>
+          
+          <marker id="arrowhead" markerWidth="8" markerHeight="6" refX="7" refY="3" orient="auto">
             <polygon points="0 0, 8 3, 0 6" fill="#475569" />
           </marker>
-          <marker id="arrowhead-rose" markerWidth="8" markerHeight="6" refX="7.5" refY="3" orient="auto">
+          <marker id="arrowhead-rose" markerWidth="8" markerHeight="6" refX="7" refY="3" orient="auto">
             <polygon points="0 0, 8 3, 0 6" fill="#fb7185" />
           </marker>
-          <marker id="arrowhead-emerald" markerWidth="8" markerHeight="6" refX="7.5" refY="3" orient="auto">
+          <marker id="arrowhead-emerald" markerWidth="8" markerHeight="6" refX="7" refY="3" orient="auto">
             <polygon points="0 0, 8 3, 0 6" fill="#34d399" />
           </marker>
           
@@ -224,5 +224,5 @@
           <pattern id="grid" width="40" height="40" patternUnits="userSpaceOnUse">
-            <path d="M 40 0 L 0 0 0 40" fill="none" stroke="#141b2e" stroke-width="0.75"/>
+            <path d="M 40 0 L 0 0 0 40" fill="none" stroke="#131b2e" stroke-width="0.75"/>
           </pattern>
         </defs>
 
@@ -229,141 +229,74 @@
         <rect width="100%" height="100%" fill="url(#grid)" rx="10"/>
 
         <!-- ========================================== -->
-        <!-- 1. FEATURE INPUT & PHYSICAL EXTENSION (Left) -->
-        <!-- ========================================== -->
-        <!-- Double-rect mask for background opacity -->
-        <rect x="30" y="160" width="190" height="280" rx="8" fill="#0b1120" stroke="#475569" stroke-width="1.5"/>
-        <rect x="30" y="160" width="190" height="280" rx="8" fill="rgba(71, 85, 105, 0.05)" stroke="none"/>
-        <text x="125" y="188" fill="#e2e8f0" font-size="12" font-weight="700" text-anchor="middle">1. 特征输入与物理扩展</text>
-        
-        <!-- Nested Box A: 6D Raw Features -->
-        <rect x="45" y="210" width="160" height="95" rx="6" fill="#0f172a" stroke="#64748b" stroke-width="1"/>
-        <text x="125" y="228" fill="#94a3b8" font-size="10" font-weight="600" text-anchor="middle">原始边坡几何/力学特征 (6D)</text>
-        <text x="55" y="248" fill="#cbd5e1" font-size="9" font-family="JetBrains Mono">&#8226; &gamma; (重度)   &nbsp; c (黏聚力)</text>
-        <text x="55" y="264" fill="#cbd5e1" font-size="9" font-family="JetBrains Mono">&#8226; &phi; (内摩擦角) &nbsp; &beta; (坡角)</text>
-        <text x="55" y="280" fill="#cbd5e1" font-size="9" font-family="JetBrains Mono">&#8226; H (坡高)     &nbsp; ru (水压比)</text>
-
-        <!-- Nested Box B: Multi-fidelity Physics -->
-        <rect x="45" y="325" width="160" height="95" rx="6" fill="#0f172a" stroke="#fbbf24" stroke-width="1"/>
-        <text x="125" y="343" fill="#fbbf24" font-size="10" font-weight="600" text-anchor="middle">多保真物理安全系数 (3D)</text>
-        <text x="55" y="365" fill="#cbd5e1" font-size="9" font-family="JetBrains Mono">&#8226; Fs_Swedish (瑞典条分法)</text>
-        <text x="55" y="381" fill="#cbd5e1" font-size="9" font-family="JetBrains Mono">&#8226; Fs_Bishop (修正毕肖普法)</text>
-        <text x="55" y="397" fill="#cbd5e1" font-size="9" font-family="JetBrains Mono">&#8226; Fs_FEM (有限元强度折减)</text>
-
-        <!-- Output indicator (9D) -->
-        <text x="125" y="458" fill="#94a3b8" font-size="9" font-style="italic" text-anchor="middle">联合重构特征向量 &isin; R&#8313;</text>
-
-        <!-- ========================================== -->
-        <!-- 2. TABPFN PROBABILISTIC ENGINE (Center-Left) -->
-        <!-- ========================================== -->
-        <rect x="270" y="255" width="170" height="90" rx="8" fill="#071a2e" stroke="#22d3ee" stroke-width="1.5" filter="url(#glow-cyan)"/>
-        <text x="355" y="282" fill="#fff" font-size="13" font-weight="700" text-anchor="middle">TabPFN 贝叶斯表格模型</text>
-        <text x="355" y="302" fill="#22d3ee" font-size="9" font-weight="600" text-anchor="middle">[核心概率预测引擎]</text>
-        <text x="355" y="324" fill="#94a3b8" font-size="9" text-anchor="middle">免调参前向自注意力推理</text>
+        <!-- 1. FEATURE INPUT (Y: 40) -->
+        <!-- ========================================== -->
+        <rect x="350" y="40" width="300" height="85" rx="8" fill="#0f172a" stroke="#475569" stroke-width="1.5"/>
+        <text x="500" y="65" fill="#e2e8f0" font-size="12" font-weight="700" text-anchor="middle">1. 特征输入与多物理量扩展 (9D)</text>
+        <text x="370" y="90" fill="#94a3b8" font-size="10">&#8226; 6维原始几何/力学参数 (c, &phi;, &gamma;, &beta;, H, ru)</text>
+        <text x="370" y="108" fill="#fbbf24" font-size="10">&#8226; 3维多保真物理安全系数 (瑞典条分法/Bishop/FEM)</text>
 
         <!-- Arrow 1 -> 2 -->
-        <line x1="220" y1="300" x2="262" y2="300" stroke="#64748b" stroke-width="1.5" marker-end="url(#arrowhead)"/>
-
-        <!-- ========================================== -->
-        <!-- 3. UNCERTAINTY QUANTIFICATION (Center) -->
-        <!-- ========================================== -->
-        <rect x="490" y="225" width="200" height="150" rx="8" fill="#1b120c" stroke="#fbbf24" stroke-width="1.5"/>
-        <text x="590" y="248" fill="#fbbf24" font-size="12" font-weight="700" text-anchor="middle">2. 三重不确定性量化</text>
-        <line x1="510" y1="258" x2="670" y2="258" stroke="rgba(251, 191, 36, 0.2)" stroke-width="1"/>
-        
-        <text x="505" y="278" fill="#cbd5e1" font-size="10" font-weight="500">&#8226; 模型犹豫度 (U_Model)</text>
-        <text x="517" y="293" fill="#64748b" font-size="8">衡量TabPFN边界概率发散程度</text>
-
-        <text x="505" y="313" fill="#cbd5e1" font-size="10" font-weight="500">&#8226; 流形未知度 (U_OOD)</text>
-        <text x="517" y="328" fill="#64748b" font-size="8">利用余弦距离度量特征偏离度</text>
-
-        <text x="505" y="348" fill="#cbd5e1" font-size="10" font-weight="500">&#8226; 力学背离差 (U_Phys)</text>
-        <text x="517" y="363" fill="#64748b" font-size="8">数据预测与物理安全系数的背离度</text>
+        <line x1="500" y1="125" x2="500" y2="155" stroke="#475569" stroke-width="1.5" marker-end="url(#arrowhead)"/>
+
+        <!-- ========================================== -->
+        <!-- 2. TABPFN ENGINE (Y: 165) -->
+        <!-- ========================================== -->
+        <rect x="350" y="165" width="300" height="70" rx="8" fill="#081e36" stroke="#22d3ee" stroke-width="1.5" filter="url(#glow-cyan)"/>
+        <text x="500" y="192" fill="#fff" font-size="13" font-weight="700" text-anchor="middle">2. TabPFN 表格先验拟合模型</text>
+        <text x="500" y="215" fill="#94a3b8" font-size="10" text-anchor="middle">免调参前向自注意力推理 &rarr; 输出原始失稳概率 P_raw</text>
 
         <!-- Arrow 2 -> 3 -->
-        <line x1="440" y1="300" x2="482" y2="300" stroke="#22d3ee" stroke-width="1.5" marker-end="url(#arrowhead)"/>
-        <text x="465" y="290" fill="#22d3ee" font-size="9" font-family="JetBrains Mono" text-anchor="middle">Pf_raw</text>
-
-        <!-- ========================================== -->
-        <!-- 4. SAFETY DISPATCH GATEWAY (Center-Right) -->
-        <!-- ========================================== -->
-        <!-- Custom Diamond / Hexagonal decision box -->
-        <polygon points="740,300 810,260 880,300 810,340" fill="#240c14" stroke="#fb7185" stroke-width="2" filter="url(#glow-rose)"/>
-        <text x="810" y="296" fill="#fff" font-size="11" font-weight="700" text-anchor="middle">风险分流门控</text>
-        <text x="810" y="313" fill="#fb7185" font-size="10" font-family="JetBrains Mono" font-weight="600" text-anchor="middle">RI &ge; &tau; ?</text>
+        <line x1="500" y1="235" x2="500" y2="265" stroke="#22d3ee" stroke-width="1.5" marker-end="url(#arrowhead)"/>
+
+        <!-- ========================================== -->
+        <!-- 3. UNCERTAINTY QUANTIFICATION (Y: 275) -->
+        <!-- ========================================== -->
+        <rect x="350" y="275" width="300" height="95" rx="8" fill="#1b120c" stroke="#fbbf24" stroke-width="1.5"/>
+        <text x="500" y="298" fill="#fbbf24" font-size="12" font-weight="700" text-anchor="middle">3. 三重不确定性量化与风险计算</text>
+        <text x="370" y="320" fill="#cbd5e1" font-size="10">&#8226; 融合: 模型犹豫度 + 几何未知度 + 力学背离差</text>
+        <text x="370" y="348" fill="#e2e8f0" font-size="11" font-weight="600">&#8226; 计算出统一的安全风险指数 RI</text>
 
         <!-- Arrow 3 -> 4 -->
-        <line x1="690" y1="300" x2="732" y2="300" stroke="#fbbf24" stroke-width="1.5" marker-end="url(#arrowhead)"/>
-        <text x="711" y="290" fill="#fbbf24" font-size="9" text-anchor="middle">RI指数</text>
-
-        <!-- ========================================== -->
-        <!-- 5. LEVEL 1 DECISION ZONE (Top-Right) -->
-        <!-- ========================================== -->
-        <rect x="715" y="70" width="190" height="110" rx="8" fill="#042116" stroke="#34d399" stroke-width="1.5" filter="url(#glow-emerald)"/>
-        <text x="810" y="95" fill="#34d399" font-size="13" font-weight="700" text-anchor="middle">一级判定区 (直接决策)</text>
-        <line x1="730" y1="108" x2="890" y2="108" stroke="rgba(52, 211, 153, 0.2)" stroke-width="1"/>
-        <text x="730" y="128" fill="#cbd5e1" font-size="9">&#8226; 置信水平极高，直接输出决策</text>
-        <text x="730" y="144" fill="#cbd5e1" font-size="9">&#8226; 拦截了 90%+ 的低风险样本</text>
-        <text x="730" y="160" fill="#cbd5e1" font-size="9">&#8226; 维持高标称准确率 &amp; 低计算量</text>
-
-        <!-- Arrow 4 -> 5 (Upward) -->
-        <line x1="810" y1="260" x2="810" y2="188" stroke="#34d399" stroke-width="1.5" marker-end="url(#arrowhead-emerald)"/>
-        <text x="825" y="220" fill="#34d399" font-size="9" font-weight="600">否 (低风险)</text>
-
-        <!-- ========================================== -->
-        <!-- 6. LEVEL 2 DECISION ZONE (Bottom-Right) -->
-        <!-- ========================================== -->
-        <rect x="715" y="420" width="190" height="120" rx="8" fill="#180e29" stroke="#a78bfa" stroke-width="1.5" filter="url(#glow-violet)"/>
-        <text x="810" y="445" fill="#a78bfa" font-size="13" font-weight="700" text-anchor="middle">二级判定区 (物理复核)</text>
-        <line x1="730" y1="458" x2="890" y2="458" stroke="rgba(167, 139, 250, 0.2)" stroke-width="1"/>
-        <text x="730" y="478" fill="#cbd5e1" font-size="9">&#8226; 高风险/边界不确定样本分流</text>
-        <text x="730" y="494" fill="#cbd5e1" font-size="9">&#8226; 极限平衡安全系数 Bishop 重算</text>
-        <text x="730" y="510" fill="#cbd5e1" font-size="9">&#8226; 触发有限元 (FEM) 物理双重校验</text>
-        <text x="730" y="526" fill="#fb7185" font-size="9" font-weight="600">&#8226; 主动拦截黑天鹅漏警点 (FN)</text>
-
-        <!-- Arrow 4 -> 6 (Downward) -->
-        <line x1="810" y1="340" x2="810" y2="412" stroke="#fb7185" stroke-width="1.5" marker-end="url(#arrowhead-rose)"/>
-        <text x="825" y="380" fill="#fb7185" font-size="9" font-weight="600">是 (安全分流)</text>
-
-        <!-- ========================================== -->
-        <!-- 7. PSCC-DR COLLABORATIVE CALIBRATION (Bottom-Center) -->
-        <!-- ========================================== -->
-        <rect x="440" y="420" width="220" height="120" rx="8" fill="#240c14" stroke="#fb7185" stroke-width="1.5"/>
-        <text x="550" y="445" fill="#fb7185" font-size="13" font-weight="700" text-anchor="middle">3. PSCC-DR 协同决策与校准</text>
-        <line x1="455" y1="458" x2="645" y2="458" stroke="rgba(251, 113, 133, 0.2)" stroke-width="1"/>
-        
-        <text x="455" y="478" fill="#cbd5e1" font-size="9">&#8226; 物理失稳概率门控自适应融合</text>
-        <text x="467" y="492" fill="#94a3b8" font-size="8">P_cal = (1-w)*P_raw + w*P_phys</text>
-        
-        <text x="455" y="510" fill="#cbd5e1" font-size="9">&#8226; 分割保形预测可靠性诊断 (Conformal)</text>
-        <text x="455" y="526" fill="#cbd5e1" font-size="9">&#8226; 输出 PURM 风险矩阵四级决策</text>
-
-        <!-- Arrow 6 -> 7 (Leftward) -->
-        <line x1="715" y1="480" x2="668" y2="480" stroke="#a78bfa" stroke-width="1.5" marker-end="url(#arrowhead)"/>
-        <text x="691" y="474" fill="#a78bfa" font-size="8" text-anchor="middle">物理复核结果</text>
-
-        <!-- Outer Boundary for Risk-Aware Framework -->
-        <rect x="250" y="40" width="750" height="520" rx="12" fill="none" stroke="#334155" stroke-width="1" stroke-dasharray="6,6"/>
-        <text x="260" y="58" fill="#64748b" font-size="10" font-weight="600">风险感知分层决策与主动安全分流框架 (Risk-Aware Hierarchical Decision Framework)</text>
-
-        <!-- ========================================== -->
-        <!-- LEGEND (Bottom Left Inside Grid) -->
-        <!-- ========================================== -->
-        <g transform="translate(30, 480)">
-          <text x="0" y="10" fill="#94a3b8" font-size="9" font-weight="600">图例说明</text>
-          
-          <rect x="0" y="20" width="12" height="8" rx="1.5" fill="#071a2e" stroke="#22d3ee" stroke-width="1"/>
-          <text x="18" y="27" fill="#64748b" font-size="8">TabPFN概率核心</text>
-
-          <rect x="0" y="32" width="12" height="8" rx="1.5" fill="#1b120c" stroke="#fbbf24" stroke-width="1"/>
-          <text x="18" y="39" fill="#64748b" font-size="8">不确定性评估层</text>
-
-          <rect x="0" y="44" width="12" height="8" rx="1.5" fill="#180e29" stroke="#a78bfa" stroke-width="1"/>
-          <text x="18" y="51" fill="#64748b" font-size="8">物理复核与重算</text>
-
-          <rect x="0" y="56" width="12" height="8" rx="1.5" fill="#240c14" stroke="#fb7185" stroke-width="1"/>
-          <text x="18" y="63" fill="#64748b" font-size="8">风险拦截/门控融合</text>
-        </g>
+        <line x1="500" y1="370" x2="500" y2="400" stroke="#fbbf24" stroke-width="1.5" marker-end="url(#arrowhead)"/>
+
+        <!-- ========================================== -->
+        <!-- 4. SAFETY DISPATCH GATEWAY (Y: 410) -->
+        <!-- ========================================== -->
+        <polygon points="500,410 590,445 500,480 410,445" fill="#240c14" stroke="#fb7185" stroke-width="2" filter="url(#glow-rose)"/>
+        <text x="500" y="440" fill="#fff" font-size="11" font-weight="700" text-anchor="middle">主动分流门控</text>
+        <text x="500" y="456" fill="#fb7185" font-size="10" font-family="JetBrains Mono" font-weight="600" text-anchor="middle">RI &ge; &tau; ?</text>
+
+        <!-- Connections from Gateway (Dashed lines to avoid overlapping) -->
+        <!-- Left line to Level 1 -->
+        <path d="M 410 445 H 200 V 520" fill="none" stroke="#34d399" stroke-width="1.5" stroke-dasharray="4,2" marker-end="url(#arrowhead-emerald)"/>
+        <text x="280" y="435" fill="#34d399" font-size="10" font-weight="600" text-anchor="middle">否 (RI &lt; &tau;)</text>
+
+        <!-- Right line to Level 2 -->
+        <path d="M 590 445 H 800 V 520" fill="none" stroke="#fb7185" stroke-width="1.5" stroke-dasharray="4,2" marker-end="url(#arrowhead-rose)"/>
+        <text x="720" y="435" fill="#fb7185" font-size="10" font-weight="600" text-anchor="middle">是 (RI &ge; &tau;)</text>
+
+        <!-- ========================================== -->
+        <!-- 5. LEVEL 1 DECISION ZONE (Y: 530, Left) -->
+        <!-- ========================================== -->
+        <rect x="50" y="530" width="300" height="100" rx="8" fill="#042116" stroke="#34d399" stroke-width="1.5"/>
+        <text x="200" y="555" fill="#34d399" font-size="13" font-weight="700" text-anchor="middle">一级判定区 (直接决策区)</text>
+        <line x1="70" y1="565" x2="330" y2="565" stroke="rgba(52, 211, 153, 0.2)" stroke-width="1"/>
+        <text x="70" y="585" fill="#cbd5e1" font-size="10">&#8226; 判定信心充沛，无需二次计算</text>
+        <text x="70" y="605" fill="#cbd5e1" font-size="10">&#8226; 直接采用 TabPFN 输出 (Stable / Failure)</text>
+
+        <!-- ========================================== -->
+        <!-- 6. LEVEL 2 DECISION ZONE (Y: 530, Right) -->
+        <!-- ========================================== -->
+        <rect x="650" y="530" width="300" height="100" rx="8" fill="#180e29" stroke="#a78bfa" stroke-width="1.5"/>
+        <text x="800" y="555" fill="#a78bfa" font-size="13" font-weight="700" text-anchor="middle">二级判定区 (物理复核与协同校准)</text>
+        <line x1="670" y1="565" x2="930" y2="565" stroke="rgba(167, 139, 250, 0.2)" stroke-width="1"/>
+        <text x="670" y="585" fill="#cbd5e1" font-size="10">&#8226; 自动安全分流 (Safety Dispatch)</text>
+        <text x="670" y="605" fill="#fb7185" font-size="10" font-weight="600">&#8226; Bishop + FEM 物理复核，门控 PSCC-DR 决策纠偏</text>
+
+        <!-- Outer Dashed Boundary for the Framework -->
+        <rect x="320" y="145" width="360" height="350" rx="12" fill="none" stroke="#334155" stroke-width="1" stroke-dasharray="6,4"/>
+        <text x="330" y="380" fill="#64748b" font-size="9" transform="rotate(-90 330 380)">分层决策与分流机制 (Risk-Aware Dispatch)</text>
       </svg>
     </div>
 
@@ -371,11 +371,11 @@
       <div class="card">
         <div class="card-header">
           <div class="card-dot cyan"></div>
-          <h3>贝叶斯表格自注意力引擎 (TabPFN)</h3>
-        </div>
-        <ul>
-          <li><strong>元学习前向推理</strong>：无需在具体下游任务上重新调参，在小样本表格数据上具有出色的拟合能力与保形概率估计。</li>
-          <li><strong>自注意力权重机制</strong>：自动根据几何相似度分配样本决策权重，输出稳定的原始失稳概率。</li>
+          <h3>自注意力概率核心 (TabPFN)</h3>
+        </div>
+        <ul>
+          <li><strong>先验表格数据拟合</strong>：在海量人工数据集上大规模离线元训练，下游“即插即用”前向推理，在中小样本上具有极优的后现预测能力。</li>
+          <li><strong>概率敏感性</strong>：相较传统神经网络与决策树，在分类概率边界提供更加保形且可靠的失稳倾向度量。</li>
         </ul>
       </div>
 
@@ -382,10 +382,10 @@
         <div class="card-header">
           <div class="card-dot amber"></div>
-          <h3>三重不确定性量化 & 安全分流</h3>
-        </div>
-        <ul>
-          <li><strong>犹豫度 + 未知度 + 力学背离差</strong>：全方位捕捉数据边界混淆、未知流形区域以及算法与传统力学规律的冲突。</li>
-          <li><strong>主动安全分流</strong>：定义风险指数 RI，当判断信心不足或处于敏感边界时，自适应分流至二级物理极限平衡与有限元复核区。</li>
+          <h3>三重不确定性与分流</h3>
+        </div>
+        <ul>
+          <li><strong>三重指标量化</strong>：融合统计模型犹豫度 $U_{\text{Model}}$、输入几何流形偏差 $U_{\text{OOD}}$ 和偏离经典力学规律的自适应背离差 $U_{\text{Phys}}$。</li>
+          <li><strong>主动安全分流</strong>：对处于混淆地带（RI较高）的 5%~10% 的高危样本触发分流机制，转交二级人工/物理验算。</li>
         </ul>
       </div>
 
@@ -392,10 +392,10 @@
         <div class="card-header">
           <div class="card-dot rose"></div>
-          <h3>PSCC-DR 协同决策与工程矩阵 (PURM)</h3>
-        </div>
-        <ul>
-          <li><strong>物理概率门控融合</strong>：利用 Bishop 物理安全系数生成物理失稳概率，作为纠偏底线，在灰色高风险区占据更大融合权重。</li>
-          <li><strong>PURM 风险决策矩阵</strong>：划分 4 个风险等级与 3 个不确定性层级，为工程设计、补充复核、加固监测等决策提供审慎科学依据。</li>
+          <h3>物理-数据协同决策 (PSCC-DR)</h3>
+        </div>
+        <ul>
+          <li><strong>物理兜底校准</strong>：二级判定区引入 Bishop 圆弧滑动面计算，若物理安全系数 $F_s$ 偏低，物理失稳概率自适应接管数据模型判断。</li>
+          <li><strong>零致命漏警拦截</strong>：测试表明，在分流 10% 后，基模型的致命漏警数（FN）显著降低，有效拦截了极端的边界失稳样本。</li>
         </ul>
       </div>
     </div>
[diff_block_end]

Please note that the above snippet only shows the MODIFIED lines from the last change. It shows up to 3 lines of unchanged lines before and after the modified lines. The actual file contents may have many more lines not shown.

---

## 🤖 Antigravity 助手回答 (2026-07-09 19:33:48)

确实，刚才的流程图在展示微观的特征和多个不确定性维度时，产生了很多“一对多”和“多对一”的交叉连线，导致整体视觉显得有些杂乱。

为了彻底解决“线条乱”的问题，我对布局进行了**两项重大优化**：
1. **简化细微连线**：将各维度的具体参数（如原始特征的 $c, \varphi$、三重不确定性的具体分项等）作为列表**直接内置在各自的流程框内部**，不再为每个微观指标单独拉线。
2. **重构为“自上而下”的垂直主干流**：数据流呈单向线性流（特征输入 $\rightarrow$ 概率预测 $\rightarrow$ 不确定性计算 $\rightarrow$ 安全门控），仅在“分流门控”处对称拆分为左右两路（一级决策区 vs. 二级物理复核区）。

您现在刷新或重新双击打开本地 HTML [cas_mfpgarf_CN_abstract_flowchart.html](file:///C:/JunzanLi_project/岩土时序/junzan/paper/cas_mfpgarf_CN_abstract_flowchart.html)，即可看到已经重构为极其清爽、美观的垂直线性架构图。

---

同时，以下是优化后、**完全没有任何交叉乱线**的极简 Mermaid 示意图：

```mermaid
graph TD
    %% 阶段 1: 数据输入
    A["1. 特征输入与多物理量扩展 (9D) <br> (6维原始参数 + 3维物理安全系数 Fs)"]
    
    %% 阶段 2: 概率引擎
    A --> B["2. TabPFN 表格先验拟合模型 <br> (免调参前向推理 &rarr; 输出原始失稳概率 P_raw)"]
    
    %% 阶段 3: 不确定性分析
    B --> C["3. 三重不确定性量化与风险计算 <br> (融合模型犹豫度、流形未知度与力学背离差 &rarr; RI)"]
    
    %% 阶段 4: 风险感知分流
    C --> D{"4. 主动安全分流门控 <br> (风险指数 RI &ge; &tau; ?)"}
    
    %% 阶段 5: 分流判定区 (左右对称分布，无交叉)
    D -- "否 (低风险/高置信)" --> E["5. 一级判定区 (直接决策) <br> (直接采用 TabPFN 概率预测)"]
    D -- "是 (高风险/边界困难)" --> F["6. 二级判定区 (物理复核与协同校准) <br> (Bishop + FEM 物理计算 & PSCC-DR 融合决策)"]

    %% 样式
    classDef default fill:#0b1329,stroke:#1e293b,stroke-width:1px,color:#f8fafc;
    classDef highlight fill:#0c4a6e,stroke:#0ea5e9,stroke-width:1.5px,color:#38bdf8;
    classDef warning fill:#240c14,stroke:#fb7185,stroke-width:1.5px,color:#fda4af;
    classDef success fill:#064e3b,stroke:#34d399,stroke-width:1.5px,color:#a7f3d0;
    
    class B highlight;
    class D,F warning;
    class E success;
```

### 优化后的三大视觉改变：
* **零交叉线**：主干单向向下，分叉对称平分，保证了论文插图级别（Publication-grade）的规整度。
* **信息聚焦**：读者一眼就能看懂论文的“特征扩展 $\rightarrow$ 模型预测 $\rightarrow$ 不确定性分流”三大核心步骤。
* **物理-数据边界清晰**：左侧为“纯数据驱动决策”，右侧为“物理兜底协同机制”，工程对比一目了然。

---

## 👤 用户提问 (2026-07-09 19:38:21)

前面3维物理安全系数是包含了FEM这些方法的吗，那这样二级判定区的方法就没意思了啊

---

## 🤖 Antigravity 助手回答 (2026-07-09 19:38:21)

您的这个质疑非常敏锐，切中了**物理信息机器学习（PIML）**以及**多保真度（Multi-fidelity）决策**的核心学术痛点。

“既然第一步的输入特征里就已经有了物理安全系数（包括简化的极限平衡法和高精度有限元），为什么在二级判定区还要用这些物理方法复核一遍？这是否多此一举？”

在学术和工程逻辑上，这两个阶段的物理方法定位和作用有着本质的不同。它们不仅不冲突，反而是论文中最核心的**“计算效率-安全刚性平衡”**卖点。原因可以从以下三个维度来解释：

### 1. 拟合输入（特征工程）与 刚性兜底（物理门控）的本质区别

* **在一级判定区**：3 维物理安全系数 $F_s$ 仅仅是被当成**普通的特征（Feature）**输入给 TabPFN 模型。
  机器学习模型（TabPFN）在面对高度复杂的非线性表格时，即使学习了 $F_s$ 的规律，但在**小样本边界模糊区**（例如 $F_s$ 在 $1.0 \sim 1.15$ 之间的极难工况），数据驱动模型依然会因为分类概率失真而产生“黑天鹅漏警点”（即将真实失稳判定为稳定，即致命漏警 FN）。此时，即便输入特征里有 $F_s$，机器学习的分类边界也“失明”了。
* **在二级判定区**：物理方法不再作为“特征”喂给模型，而是作为**“刚性门控（Hard Constraint）”**直接介入决策。
  当 $RI \ge \tau$ 时，二级判定区通过物理公式（PSCC-DR 协同校准）直接重构决策：
  $$P_{f,\mathrm{cal}} = P_{f,\mathrm{raw}} \cdot (1 - w) + P_{f,\mathrm{phys}} \cdot w$$
  当模型犹豫不决时，协同权重 $w \to 1$，物理安全系数 $F_s$（经 Sigmoid 门控映射为 $P_{f,\mathrm{phys}}$）将**一票否决**数据模型的错误判断。这相当于在机器学习做完决策后，加了一道**不受数据噪声干扰的物理防线**。

---

### 2. 多保真度（Multi-fidelity）与数据来源的精度阶梯

在实际工程中，物理安全系数的计算依赖于**参数精度**和**模型保真度**：
* **前期的 3 维物理特征（低保真度 Low-fidelity）**：
  在对成千上万个边坡进行大范围初筛时，前期的 $F_s$ 往往是基于**快速勘察参数估算**、简化的力学模型（例如一维条分）快速算出来的。它只扮演“粗筛选特征”角色，让 TabPFN 模型知道一个大概的物理背景。
* **二级复核物理方法（高保真度 High-fidelity）**：
  当样本被判定为高危（$RI \ge \tau$）分流到二级判定区后，触发的是**高精度物理复核**。这包括：进行现场原位补充测试（重测抗剪强度参数 $c, \varphi$）、采用高精度三维有限元（FEM）精细化建模。用精度更高的物理规律，去校准模型对边界模糊样本的判断。

---

### 3. 计算开销的经济性：为什么不一开始就全部用高精度的 FEM 重算？

这是本论文最核心的**工程落地卖点**：
* **物理法（尤其是 FEM 强度折减法）的致命缺点是计算极其昂贵**。在面对数十万个监测工况或大范围滑坡风险排查时，对每个样本都运行一次有限元建模和三维迭代，在算力和时间上是根本无法承受的。
* **主动安全分流机制的精妙在于**：
  * **一级判定区（快车道）**：TabPFN 模型利用前期的估算特征，在几毫秒内**极速筛除 90% 以上绝对安全或绝对危险的常规工坡**，计算成本几乎为零。
  * **二级判定区（慢车道）**：只将那 **5% ~ 10% 处于分类边界灰色死角、模型算不准的高危样本**分流出来。此时，工程师可以将宝贵的算力和时间，精准投放到这极少数的高危样本上，进行精细化 Bishop 或有限元（FEM）重算。

### 总结对比：

| 阶段 | 物理 $F_s$ 的身份 | 数据来源精度 | 目的 | 计算开销 |
| :--- | :--- | :--- | :--- | :--- |
| **特征输入层** | **辅助特征**（作为 Table 特征之一） | 低/中保真（估算参数、快速算法） | 协助 TabPFN 进行数据分类 | 极低（一次性快速计算） |
| **二级判定区** | **物理决策门控**（刚性兜底约束） | 高保真（精细化重建模、参数重测） | 强行纠正数据驱动的致命漏判（FN） | 极高（仅对 5%-10% 困难工况使用） |

因此，正是这种**“先利用低成本物理特征初筛 $\rightarrow$ 再用高成本物理方法对少数困难样本刚性兜底”**的设计，才使得整个框架在工程上兼具了**“高计算效率”**与**“零致命漏洞的安全性”**。

---

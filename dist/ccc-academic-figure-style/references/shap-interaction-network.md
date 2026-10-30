# SHAP 二阶特征交互环形弦网络图规范与范例 (SHAP Second-Order Feature Interaction Network)

> **核心用途**：
> 用于解构树模型（XGBoost / LightGBM / CatBoost / Random Forest）基于 `shap.TreeExplainer(model).shap_interaction_values(X)` 计算得到的二阶特征交互张量 $\Phi \in \mathbb{R}^{N \times M \times M}$，在同一张极坐标环形弦网络图中同时呈现：
> 1. **主效应贡献（Self Interaction Strength, 对角线元素 $\mathrm{mean}(|\Phi_{i,i}|)$）**：圆周节点的粒径大小与填充灰度；
> 2. **两两非线性交叉协同效应（Cross Interaction Strength, 非对角线元素 $2\times\mathrm{mean}(|\Phi_{i,j}|)$）**：节点间二次贝塞尔曲线（Quadratic Bézier Chord）的线宽、线型与灰度。

---

## 1. 范例效果图

- 单面板全局交互网络图：`references/shap-interaction-network-single.png`
- 双面板全局 vs. 边界子空间对比网络图：`references/shap-interaction-network-dual.png`

---

## 2. 核心视觉设计规范（黑白印刷双图例解耦）

在纯黑白/灰度印刷风格下，如果底部两个图例都使用常规矩形灰度渐变条，`Self Interaction Strength` 与 `Cross Interaction Strength` 会显得完全雷同。本规范强制采用**几何形态 + 线型 + 灰度三重视觉通道**对两个图例进行彻底解耦：

1. **外圈特征节点与左侧图例 `Self Interaction Strength (Node)`**：
   - **排序定位**：按特征自身主效应强度 $\mathrm{mean}(|\Phi_{i,i}|)$ 降序排列，首位核心主导特征固定置于正上方 12 点钟方向（$\theta_0 = \pi/2$），其余特征顺时针均匀分布于半径 $R = 0.76$ 的圆周上。
   - **双环高对比度节点**：外环为纯白底黑边细环（`edgecolor='#111111', lw=1.1`），内环为随主效应强度从浅银灰（`#F2F2F2`）向深炭黑（`#141414`）过渡的实心圆，中心标注保留两位小数的数值（深色底配白字，浅色底配黑字）。
   - **左下图例（5 级递增双环圆节点）**：严禁使用矩形渐变条，必须直接绘制 **5 个粒径与填充灰度同步递增的双环圆**（由小号浅白双环圆递增至大号深黑双环圆），中间以细点线串联，下方标注最小值、中位值与最大值。

2. **内部贝塞尔交叉弦与右侧图例 `Cross Interaction Strength (Chord)`**：
   - **二次贝塞尔内凹弦线**：连接节点 $p_0 = (x_i, y_i)$ 与 $p_2 = (x_j, y_j)$，控制点取向圆心收缩的 $p_1 = 0.18 \times \frac{p_0 + p_2}{2}$，形成优美内凹的弧形弦线。
   - **3 级线型 + 线宽 + 灰度协同编码**：
     - **弱交互（$\text{ratio} < 0.20$）**：细浅灰点线 `ls=(0, (1.5, 1.8))`
     - **中等交互（$0.20 \le \text{ratio} < 0.50$）**：中灰虚线 `ls=(0, (4.5, 2.0))`
     - **强耦合主轴（$\text{ratio} \ge 0.50$）**：深灰至纯黑粗实线 `ls='-'`（线宽随 $\text{ratio}^{1.35}$ 从 `0.9 pt` 递增至 `5.9 pt`）
   - **右下图例（4 段递进线型胶囊框）**：在圆角胶囊框内依次展示 **点线 $\to$ 虚线 $\to$ 深灰粗实线 $\to$ 纯黑特粗实线** 四段真实弦线样本，使读者无需阅读文字说明即可直觉区分“左图例看圆节点、右图例看连线弦”。

3. **字体与外框标准**：
   - 全图强制使用 `Times New Roman`（`mathtext.fontset = 'stix'`，`pdf.fonttype = 42`）。
   - 外围采用规整几何虚线框 `ls=(0, (5, 3))` 界定空间范围，防文字裁切与重叠。

---

## 3. 快速复用脚本与接口

- **可复用绘图组件库**：`scripts/shap_interaction_network_style.py`
  提供核心函数：
  - `plot_interaction_network_panel(ax, inter_matrix, feat_names, title_main, title_sub)`
  - `draw_self_node_legend(...)`
  - `draw_cross_edge_legend(...)`
- **完整可运行实测范例**：`scripts/demo_shap_interaction_network.py`
  内置深南高铁 1,305 条隧道掌子面实测数据的真实二阶 SHAP 交互矩阵（含全等级全局矩阵与 II–III 级稀缺硬岩边界矩阵），可直接一键生成单面板与双面板 PDF/PNG 矢量图。

# Grounded Academic Monochrome & Grayscale Style (踏实黑白灰度学术图表规范)

> **设计哲学**：
> 告别千篇一律、视觉疲劳的高饱和度“红蓝渐变”配色，回归国际顶尖工科与物理学期刊（如 *Combustion and Flame*, *Fire Safety Journal*, *Cement and Concrete Research*, *International Journal of Heat and Mass Transfer*, *Elsevier / Springer* 经典工程期刊）最受青睐的**踏实黑白灰度与单色几何学术风格**。
>
> 这种风格具备三大不可替代的工程与学术优势：
> 1. **100% 打印复印保真度**：彻底免疫黑白激光打印、胶印出版、黑白复印与墨水屏阅读，零色彩失真；
> 2. **几何拓扑与信息解耦**：依靠几何标记形状、线型规律与工程测距标注传递信息，不依赖读者色觉感知；
> 3. **极高视觉重量感与学术威严感**：纯黑白全围合边框与内向主副刻度，呈现出权威严谨的实验室仪器级测定质感。

---

## 1. 核心视觉规范与要素清单 (Style Checklist)

| 视觉要素 | 经典黑白风格规范 (Monochrome / Grayscale) | 实现方式 / 参数 |
|---|---|---|
| **画板基底** | 纯白无底色，默认关闭网格线 (`grid=False`)，突出数据本身 | `axes.facecolor = '#FFFFFF'`, `axes.grid = False` |
| **全围合边框** | 矩形四边框（上下左右）全部实线闭合，线宽中等 | `spines.set_color('#000000')`, `linewidth=0.9` |
| **四面内向刻度** | 上下左右四面轴线全部开启朝内刻度（`direction='in'`） | `xtick.direction='in'`, `ytick.direction='in'`, `top=True`, `right=True` |
| **内向精细副刻度** | 强制开启内向副刻度，营造实验室仪器测读质感 | `minor.visible=True`, `AutoMinorLocator(2)` |
| **曲线标记序列** | 多曲线同图时，统一采用白底黑边几何标记序列 | 方形 `s`、圆形 `o`、正三角 `^`、菱形 `d`、五角星 `*` |
| **标记样式** | `markerfacecolor='#FFFFFF'`, `markeredgecolor='#000000'` | `markeredgewidth=0.9~1.0`, `markersize=5.0~5.5` |
| **试验 vs 预测对比** | 实测/观测真值用**纯黑实心点**；计算/预测值用**纯白空心点** | 实测：`fc='k', ec='k'`；预测：`fc='w', ec='k', lw=1.1` |
| **微高亮/阈值线** | 仅用于核心失效限值或判定准则（如 400 °C 判据），采用深砖红点划线 | `color='#C00000'`, `linestyle='-.'`, `linewidth=1.0` |
| **工程测距与投影** | 拐点/交点引出垂直虚线，水平尺寸箭头配白底矩形数字框 | `ax.annotate(..., arrowprops=dict(arrowstyle="->"))` |
| **全局字体** | 统一强制采用 Times New Roman，数学公式采用 STIX | `font.family='serif'`, `mathtext.fontset='stix'` |

---

## 2. 颜色与标记映射字典 (Color & Marker Tokens)

### 2.1 经典几何标记序列 (White-Filled Markers)
```python
# 多条曲线对比的标准几何序列（按顺序取用）
MONOCHROME_MARKERS = [
    's',  # 1: 方形 (Square)
    'o',  # 2: 圆形 (Circle)
    '^',  # 3: 正三角 (Triangle Up)
    'd',  # 4: 细菱形 (Diamond)
    '*',  # 5: 五角星 (Five-pointed Star)
    'v',  # 6: 倒三角 (Triangle Down)
    'p',  # 7: 五边形 (Pentagon)
    'h',  # 8: 六边形 (Hexagon)
]

# 曲线与标记默认参数
LINE_MARKER_KWARGS = {
    "color": "#000000",
    "linewidth": 0.9,
    "markerfacecolor": "#FFFFFF",
    "markeredgecolor": "#000000",
    "markeredgewidth": 0.9,
    "markersize": 5.2,
}
```

### 2.2 试验实测 vs 模型预测对比规范 (Observation vs. Determination)
```python
# 试验观测 / 地面真实值 (Ground Truth)
OBSERVATION_STYLE = {
    "marker": "o",
    "markerfacecolor": "#000000",  # 纯黑实心
    "markeredgecolor": "#000000",
    "markersize": 6.5,
    "label": "Observation",
}

# 模型推导 / 计算判定值 (Model / Determination)
DETERMINATION_STYLE = {
    "marker": "o",
    "markerfacecolor": "#FFFFFF",  # 纯白空心
    "markeredgecolor": "#000000",
    "markeredgewidth": 1.2,
    "markersize": 6.5,
    "label": "Determination",
}
```

### 2.3 关键准则/阈值微强调线 (Subtle Threshold Accent)
在纯黑白图纸中，若存在关键安全边界、相变温度或临界失效荷载：
- **微克制红线方案**：采用深砖红点划线（`#C00000`, `linestyle='-.'`），在彩色 PDF 中一目了然，在黑白打印中自动映射为清晰的中灰虚线，永不破坏阅读。
- **纯粹黑白方案**：采用黑色粗点划线（`#000000`, `linestyle='-.'`, `linewidth=1.0`）。

---

## 3. Matplotlib 全局环境初始化配置 (rcParam Setup)

```python
import matplotlib.pyplot as plt
from matplotlib.ticker import AutoMinorLocator

def apply_monochrome_academic_style():
    plt.rcParams.update({
        # 1. 字体体系：纯正学术 Times New Roman
        "font.family": "serif",
        "font.serif": ["Times New Roman", "DejaVu Serif", "serif"],
        "mathtext.fontset": "stix",
        
        # 2. 坐标轴与边框：全围合经典矩形边框
        "axes.edgecolor": "#000000",
        "axes.linewidth": 0.9,
        "axes.facecolor": "#FFFFFF",
        "axes.labelcolor": "#000000",
        "axes.labelsize": 10.0,
        "axes.titlesize": 10.0,
        "axes.grid": False,  # 默认关闭网格
        
        # 3. 刻度系统：四面全封闭内向刻度 (4-Sided Inward)
        "xtick.direction": "in",
        "ytick.direction": "in",
        "xtick.top": True,
        "ytick.right": True,
        "xtick.bottom": True,
        "ytick.left": True,
        
        # 主刻度参数
        "xtick.major.size": 5.0,
        "xtick.major.width": 0.8,
        "ytick.major.size": 5.0,
        "ytick.major.width": 0.8,
        
        # 副刻度参数 (精细实验室质感)
        "xtick.minor.size": 2.8,
        "xtick.minor.width": 0.6,
        "xtick.minor.visible": True,
        "ytick.minor.size": 2.8,
        "ytick.minor.width": 0.6,
        "ytick.minor.visible": True,
        
        "xtick.labelsize": 9.0,
        "ytick.labelsize": 9.0,
        
        # 图例：简洁实心白底带细黑框
        "legend.frameon": True,
        "legend.framealpha": 1.0,
        "legend.edgecolor": "#000000",
        "legend.fancybox": False,
        "legend.fontsize": 8.2,
        
        # 导出：300 DPI 印刷级紧凑导出
        "savefig.dpi": 300,
        "savefig.bbox": "tight",
        "figure.facecolor": "#FFFFFF",
    })
```

---

## 4. 典型场景实施范例

### 场景 A：多工况曲线演化 + 临界阈值 + CAD 测距标注 (如温度场/应变分布)
详见脚本：`skills/ccc-academic-figure-style/scripts/demo_fig13_monochrome.py`

关键技术点：
1. **多曲线绘制**：循环调用 `MONOCHROME_MARKERS`，设置 `markerfacecolor='#FFFFFF'` 与 `markeredgecolor='#000000'`；
2. **CAD 工程测距箭头**：
   ```python
   ax.annotate(
       "",
       xy=(x_target, y_level),
       xytext=(0, y_level),
       arrowprops=dict(arrowstyle="->", color="#000000", lw=0.7, mutation_scale=7)
   )
   ax.text(x_target * 0.45, y_level, "0.74m", ha="center", va="center", fontsize=7.8,
           bbox=dict(boxstyle="square,pad=0.18", fc="#FFFFFF", ec="#000000", lw=0.6))
   ```
3. **拐点投影线**：
   ```python
   ax.plot([x_target, x_target], [y_start, y_end], color="#555555", linestyle="--", linewidth=0.6)
   ```

### 场景 B：试验值与模拟值散点对标图 (如火灾蔓延距离/断裂承载力)
1. **实测点**：使用 `ax.scatter(..., marker='o', c='#000000', edgecolors='#000000', s=45, label='Observation')`
2. **推导点**：使用 `ax.scatter(..., marker='o', c='#FFFFFF', edgecolors='#000000', linewidths=1.2, s=45, label='Determination')`
3. **坐标轴**：开启四面刻度与副刻度：
   ```python
   ax.yaxis.set_minor_locator(AutoMinorLocator(2))
   ax.tick_params(which="both", direction="in", top=True, right=True)
   ```

### 场景 C：经典黑白柱状图 (Hatch Patterns & Grayscale)
在无色情况下，使用黑白纹理区隔各组别：
```python
# 纹理样式定义
HATCH_PATTERNS = ['', '///', '\\\\\\', 'xxx', '...', '+++']
GRAY_LEVELS = ['#FFFFFF', '#E0E0E0', '#A0A0A0', '#606060', '#000000']

# 绘制示例
ax.bar(x, y, width=0.35, color='white', edgecolor='black', linewidth=1.0, hatch='//', label='Group A')
```

---

## 5. 论文正文与排版配合原则

1. **题注说明规范**：
   在图题注（Caption）中必须显式定义标记代表的物理含义，例如：
   > *Fig. 13. Determination of the fire spread distance based on the longitudinal maximum ceiling temperature rise: (a) longitudinal temperature distributions under various heat release rates, where horizontal dash-dotted line denotes the 400 °C ignition threshold; (b) comparison between experimental observations (solid circles) and values determined from temperature rise curves (open circles).*
2. **正文引用与呼应**：
   在正文分析段落中，明确区分实心点（实测）与空心点（推导），解释拐点物理机制（如火焰附着顶棚后的热烟气单向扩散与对流换热规律）。


### 场景 D：SHAP 二阶特征交互环形弦网络图 (Circular Chord Network with Decoupled Node/Chord Legends)
详见规范文档：`references/shap-interaction-network.md` 与脚本 `scripts/shap_interaction_network_style.py`、`scripts/demo_shap_interaction_network.py`。
- **左侧圆节点图例 (`Self Interaction Strength (Node)`)**：5 级粒径与灰度同步递增的双环圆节点；
- **右侧连线弦图例 (`Cross Interaction Strength (Chord)`)**：胶囊框内展示点线 $\to$ 虚线 $\to$ 深灰实线 $\to$ 纯黑粗实线 4 级递进弦线；
- **标准范例效果图**：`references/shap-interaction-network-single.png`（单面板）、`references/shap-interaction-network-dual.png`（双面板）。

"""
Academic Monochrome & Grayscale Figure Style (踏实黑白灰度学术图表风格库)
========================================================================
Design Philosophy:
- Publication-ready standards for top engineering/mechanics journals (Combustion & Flame, 
  Fire Safety Journal, Cement & Concrete Composites, Nature/Elsevier standard).
- 100% loss-free readability in grayscale printing and black-and-white photocopy.
- Pure black/white/gray tones with distinctive geometric markers (square, circle, triangle, diamond, star).
- Classic enclosed 4-sided box with 4-sided inward-pointing major and minor ticks.
- Subtle optional single-accent threshold line (e.g., muted crimson #B22222 dash-dot).
"""

import matplotlib.pyplot as plt
from matplotlib.ticker import AutoMinorLocator
import numpy as np

# 1. 经典几何标记序列 (默认白心黑边)
MONOCHROME_MARKERS = ['s', 'o', '^', 'd', '*', 'v', 'p', 'h']

# 2. 灰度与填充层级 (0: 纯黑 -> 1: 纯白)
GRAYSCALE_5 = ["#000000", "#404040", "#808080", "#C0C0C0", "#FFFFFF"]
GRAYSCALE_6 = ["#000000", "#333333", "#666666", "#999999", "#CCCCCC", "#FFFFFF"]

# 3. 经典学术对比对 (实测 vs 预测 / 试验 vs 模拟)
OBSERVATION_STYLE = {
    "marker": "o",
    "markerfacecolor": "#000000",
    "markeredgecolor": "#000000",
    "markeredgewidth": 1.0,
    "markersize": 6.5,
    "color": "#000000",
    "label": "Observation",
}

DETERMINATION_STYLE = {
    "marker": "o",
    "markerfacecolor": "#FFFFFF",
    "markeredgecolor": "#000000",
    "markeredgewidth": 1.1,
    "markersize": 6.5,
    "color": "#000000",
    "label": "Determination",
}

# 4. 关键物理阈值线 / 失效限值 (微克制单色高亮线)
THRESHOLD_RED_STYLE = {
    "color": "#C00000",  # 深砖红 / 绯红微强调，在黑白打印中自动呈中灰，彩色中清晰可辨
    "linestyle": "-.",
    "linewidth": 1.0,
    "alpha": 0.85,
}

THRESHOLD_BLACK_STYLE = {
    "color": "#000000",
    "linestyle": "--",
    "linewidth": 0.9,
    "alpha": 0.75,
}

def apply_academic_monochrome_rc():
    """
    全局配置 Matplotlib rcParams 为经典工科黑白论文风格
    """
    plt.rcParams.update({
        # 字体统一为 Times New Roman 与数学 STIX 字体
        "font.family": "serif",
        "font.serif": ["Times New Roman", "DejaVu Serif", "serif"],
        "mathtext.fontset": "stix",
        
        # 坐标轴与边框：全围合经典矩形框
        "axes.edgecolor": "#000000",
        "axes.linewidth": 0.9,
        "axes.facecolor": "#FFFFFF",
        "axes.labelcolor": "#000000",
        "axes.labelsize": 10.5,
        "axes.titlesize": 10.5,
        "axes.grid": False,  # 默认纯白背景，无网格干扰
        
        # 刻度系统：四面全围合朝内 (4-Sided Inward Ticks)
        "xtick.direction": "in",
        "ytick.direction": "in",
        "xtick.top": True,
        "ytick.right": True,
        "xtick.bottom": True,
        "ytick.left": True,
        
        # 主副刻度线长与线宽
        "xtick.major.size": 5.0,
        "xtick.major.width": 0.8,
        "xtick.minor.size": 2.8,
        "xtick.minor.width": 0.6,
        "xtick.minor.visible": True,
        
        "ytick.major.size": 5.0,
        "ytick.major.width": 0.8,
        "ytick.minor.size": 2.8,
        "ytick.minor.width": 0.6,
        "ytick.minor.visible": True,
        
        "xtick.labelsize": 9.5,
        "ytick.labelsize": 9.5,
        
        # 图例样式
        "legend.frameon": True,
        "legend.framealpha": 1.0,
        "legend.edgecolor": "#000000",
        "legend.fancybox": False,
        "legend.fontsize": 8.5,
        
        # 保存参数
        "savefig.dpi": 300,
        "savefig.bbox": "tight",
        "figure.facecolor": "#FFFFFF",
    })

def setup_academic_box(ax):
    """
    对指定的 Axes 对象实施严格的四面朝内刻度与完整边框设置
    """
    ax.tick_params(which="both", direction="in", top=True, right=True)
    ax.minorticks_on()
    for spine in ax.spines.values():
        spine.set_color("#000000")
        spine.set_linewidth(0.9)

def add_dimension_annotation(ax, x0, x1, y, text, text_y_offset=0, box=True):
    """
    绘制工程测距标注箭头与数值标签框 (例如 0.74m, 1.49m)
    """
    # 尺寸横线与双向/单向箭头
    ax.annotate(
        "",
        xy=(x1, y),
        xytext=(x0, y),
        arrowprops=dict(
            arrowstyle="->",
            color="#000000",
            lw=0.75,
            mutation_scale=8,
        ),
    )
    # 标签文本框
    bbox_props = dict(boxstyle="square,pad=0.2", fc="#FFFFFF", ec="#000000", lw=0.6) if box else None
    ax.text(
        (x0 + x1) / 2.0,
        y + text_y_offset,
        text,
        ha="center",
        va="center",
        fontsize=8.0,
        fontfamily="Times New Roman",
        bbox=bbox_props,
    )

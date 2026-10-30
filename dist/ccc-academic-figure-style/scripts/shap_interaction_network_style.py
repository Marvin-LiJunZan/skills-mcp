"""
SHAP Second-Order Feature Interaction Network Style Module (CCC Academic Monochrome Persona)
Provides reusable circular chord network plotting with dual-channel decoupled legends:
- Left Legend: Graduated Double-Ring Circles (Node Size + Grayscale Shade) for Self Interaction Strength
- Right Legend: 4-Stage Line-Style & Thickness Capsule (Dotted -> Dashed -> Solid -> Thick Black Solid) for Cross Interaction Strength
"""

import numpy as np
import matplotlib.pyplot as plt
import matplotlib.patches as patches
from matplotlib.patches import FancyBboxPatch, Circle
from matplotlib.colors import LinearSegmentedColormap, Normalize


def apply_shap_network_rcparams():
    """Applies strict Times New Roman & publication vector font settings."""
    plt.rcParams.update({
        'font.family': 'Times New Roman',
        'font.serif': ['Times New Roman', 'DejaVu Serif', 'serif'],
        'mathtext.fontset': 'stix',
        'axes.unicode_minus': False,
        'pdf.fonttype': 42,
        'ps.fonttype': 42,
    })


def draw_self_node_legend(ax, x_center, y_center, width, cmap, vmin, vmax, title="Self Interaction Strength (Node)", zorder=20):
    """
    Draws a graduated 5-circle Node legend (varying both circle radius and grayscale fill)
    so 'Self Interaction Strength' is visually linked directly to the circular nodes.
    """
    x0 = x_center - width / 2
    x1 = x_center + width / 2

    ax.plot([x0 + 0.06, x1 - 0.06], [y_center, y_center],
            color='#BBBBBB', lw=0.8, ls=(0, (2, 2)), zorder=zorder)

    n_steps = 5
    xs = np.linspace(x0 + 0.08, x1 - 0.08, n_steps)
    ratios = np.linspace(0.0, 1.0, n_steps)

    for xp, r_ratio in zip(xs, ratios):
        rad = 0.028 + 0.030 * r_ratio
        fill_c = cmap(r_ratio)
        halo = Circle((xp, y_center), rad + 0.006, facecolor='white',
                      edgecolor='#111111', lw=0.9, zorder=zorder + 1)
        ax.add_patch(halo)
        inner = Circle((xp, y_center), rad, facecolor=fill_c,
                       edgecolor='white', lw=0.6, zorder=zorder + 2)
        ax.add_patch(inner)

    ax.text(x_center, y_center + 0.088, title, ha='center', va='bottom',
            fontsize=9.8, fontweight='bold', fontfamily='Times New Roman',
            color='#000000', zorder=zorder + 3)

    vmid = 0.5 * (vmin + vmax)
    for pos_x, val in [(x0 + 0.08, vmin), (x_center, vmid), (x1 - 0.08, vmax)]:
        ax.text(pos_x, y_center - 0.078, f"{val:.2f}", ha='center', va='top',
                fontsize=9.2, fontweight='bold', fontfamily='Times New Roman',
                color='#111111', zorder=zorder + 3)


def draw_cross_edge_legend(ax, x_center, y_center, width, height, cmap, vmin, vmax, title="Cross Interaction Strength (Chord)", zorder=20):
    """
    Draws a 4-stage line-style + thickness progression (dotted -> dashed -> solid -> thick black solid)
    inside a rounded capsule frame so 'Cross Interaction Strength' is linked directly to the chords.
    """
    x0 = x_center - width / 2
    x1 = x_center + width / 2

    n_segs = 4
    seg_edges = np.linspace(x0 + 0.02, x1 - 0.02, n_segs + 1)
    seg_styles = [
        (0.12, 1.2, (0, (1.5, 1.8))),  # Weak: thin light-gray dotted
        (0.40, 2.2, (0, (4.0, 2.0))),  # Moderate-low: medium-gray dashed
        (0.70, 3.6, '-'),              # Moderate-high: dark-gray solid
        (0.98, 5.4, '-'),              # Strong: thick pitch-black solid
    ]

    frame_h = height * 1.35
    box = FancyBboxPatch(
        (x0, y_center - frame_h / 2), width, frame_h,
        boxstyle=f"round,pad=0.0,rounding_size={frame_h/2}",
        facecolor='#FAFAFA', edgecolor='#666666', lw=0.75, ls='-', zorder=zorder
    )
    ax.add_patch(box)

    for s_idx in range(n_segs):
        sx0 = seg_edges[s_idx] + 0.022
        sx1 = seg_edges[s_idx + 1] - 0.022
        r_val, lw_val, ls_val = seg_styles[s_idx]
        c_val = cmap(r_val)
        ax.plot([sx0, sx1], [y_center, y_center],
                color=c_val, lw=lw_val, ls=ls_val,
                solid_capstyle='round', zorder=zorder + 2)

    ax.text(x_center, y_center + 0.088, title, ha='center', va='bottom',
            fontsize=9.8, fontweight='bold', fontfamily='Times New Roman',
            color='#000000', zorder=zorder + 3)

    vmid = 0.5 * (vmin + vmax)
    for pos_x, val in [(x0 + 0.06, vmin), (x_center, vmid), (x1 - 0.06, vmax)]:
        ax.text(pos_x, y_center - 0.078, f"{val:.2f}", ha='center', va='top',
                fontsize=9.2, fontweight='bold', fontfamily='Times New Roman',
                color='#111111', zorder=zorder + 3)


def plot_interaction_network_panel(ax, inter_matrix, feat_names, title_main, title_sub):
    """
    Renders a single circular chord network panel from a square symmetric interaction matrix `inter_matrix`:
    - Diagonal elements `inter_matrix[i, i]` represent Self Interaction Strength
    - Off-diagonal elements `2 * inter_matrix[i, j]` represent pairwise Cross Interaction Strength
    """
    apply_shap_network_rcparams()
    ax.set_xlim(-1.68, 1.68)
    ax.set_ylim(-1.76, 1.72)
    ax.set_aspect('equal')
    ax.axis('off')

    border = patches.Rectangle(
        (-1.60, -1.68), 3.20, 3.32,
        facecolor='#FFFFFF', edgecolor='#333333', lw=1.0, ls=(0, (5, 3)), zorder=0
    )
    ax.add_patch(border)

    ax.text(0, 1.48, title_main, ha='center', va='center',
            fontsize=14.5, fontweight='bold', fontfamily='Times New Roman',
            color='#000000', zorder=10)
    ax.text(0, 1.33, title_sub, ha='center', va='center',
            fontsize=11.0, fontweight='bold', fontfamily='Times New Roman',
            color='#222222', zorder=10)

    diag_vals = np.diag(inter_matrix).copy()
    order = np.argsort(diag_vals)[::-1]
    inter_sorted = inter_matrix[np.ix_(order, order)]
    names_sorted = [feat_names[i] for i in order]
    self_vals = np.diag(inter_sorted)

    n = len(names_sorted)
    R = 0.76
    angles = [np.pi / 2 - i * (2 * np.pi / n) for i in range(n)]
    coords = np.array([[R * np.cos(a), R * np.sin(a)] for a in angles])

    cmap_self = LinearSegmentedColormap.from_list(
        'mono_self',
        ['#F2F2F2', '#CCCCCC', '#8C8C8C', '#4D4D4D', '#141414']
    )
    cmap_cross = LinearSegmentedColormap.from_list(
        'mono_cross',
        ['#E2E2E2', '#B8B8B8', '#808080', '#404040', '#050505']
    )

    pairs = []
    for i in range(n):
        for j in range(i + 1, n):
            val = 2.0 * inter_sorted[i, j]
            pairs.append((i, j, val))

    cross_vals = np.array([p[2] for p in pairs])
    c_min, c_max = float(np.min(cross_vals)), float(np.max(cross_vals))
    s_min, s_max = float(np.min(self_vals)), float(np.max(self_vals))

    norm_cross = Normalize(vmin=c_min, vmax=c_max)
    norm_self = Normalize(vmin=s_min, vmax=s_max)

    pairs_sorted = sorted(pairs, key=lambda x: x[2])

    t_vals = np.linspace(0, 1, 80)
    for idx_rank, (i, j, val) in enumerate(pairs_sorted):
        p0 = coords[i]
        p2 = coords[j]
        mid = 0.5 * (p0 + p2)
        p1 = 0.18 * mid

        curve = (
            ((1 - t_vals) ** 2)[:, None] * p0
            + (2 * (1 - t_vals) * t_vals)[:, None] * p1
            + (t_vals ** 2)[:, None] * p2
        )

        ratio = (val - c_min) / (c_max - c_min + 1e-9)
        lw = 0.9 + 5.0 * (ratio ** 1.35)
        color = cmap_cross(norm_cross(val))
        if ratio < 0.20:
            ls = (0, (1.5, 1.8))
        elif ratio < 0.50:
            ls = (0, (4.5, 2.0))
        else:
            ls = '-'
        alpha = 0.65 + 0.35 * ratio

        ax.plot(curve[:, 0], curve[:, 1], color=color, lw=lw, ls=ls, alpha=alpha,
                solid_capstyle='round', zorder=2 + idx_rank * 0.1)

    for i in range(n):
        x, y = coords[i]
        s_val = self_vals[i]
        s_ratio = (s_val - s_min) / (s_max - s_min + 1e-9)

        node_r = 0.088 + 0.048 * s_ratio
        node_color = cmap_self(norm_self(s_val))

        halo = Circle((x, y), node_r + 0.010, facecolor='white', edgecolor='#111111', lw=1.1, zorder=15)
        ax.add_patch(halo)

        circle = Circle((x, y), node_r, facecolor=node_color, edgecolor='white', lw=0.9, zorder=16)
        ax.add_patch(circle)

        text_color = 'white' if s_ratio > 0.45 else '#000000'
        ax.text(x, y, f"{s_val:.2f}", ha='center', va='center',
                fontsize=8.5, fontweight='bold', fontfamily='Times New Roman',
                color=text_color, zorder=17)

        angle = angles[i]
        label_r = R + node_r + 0.095
        lx = label_r * np.cos(angle)
        ly = label_r * np.sin(angle)

        cos_a = np.cos(angle)
        sin_a = np.sin(angle)
        if abs(cos_a) < 0.2:
            ha = 'center'
        elif cos_a > 0:
            ha = 'left'
        else:
            ha = 'right'

        va = 'bottom' if sin_a > 0.5 else ('top' if sin_a < -0.5 else 'center')

        ax.text(lx, ly, names_sorted[i], ha=ha, va=va,
                fontsize=10.2, fontweight='bold', fontfamily='Times New Roman',
                color='#000000', zorder=18)

    draw_self_node_legend(
        ax, x_center=-0.72, y_center=-1.40, width=1.18,
        cmap=cmap_self, vmin=s_min, vmax=s_max,
        title="Self Interaction Strength (Node)", zorder=20
    )
    draw_cross_edge_legend(
        ax, x_center=0.72, y_center=-1.40, width=1.18, height=0.072,
        cmap=cmap_cross, vmin=c_min, vmax=c_max,
        title="Cross Interaction Strength (Chord)", zorder=20
    )

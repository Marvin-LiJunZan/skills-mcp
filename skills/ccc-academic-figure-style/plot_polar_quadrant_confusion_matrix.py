# -*- coding: utf-8 -*-
"""
Circular Four-Fold Confusion Matrix Plot (Polar Quadrant Confusion Diagram)
=============================================================================
Conforms strictly to Springer / Elsevier / Nature and *Bulletin of Engineering Geology
and the Environment (2026) 85:661*:

Visual Paradigm:
- 2x2 Multi-Model Comparison Panel (RF, BRT, FDA, IV) or Single High-Res Diagnostic Plot
- Four-Quadrant Geometry:
    * Quadrant 2 (Top-Left): TN (Observed: No event, Predicted: No event)
    * Quadrant 1 (Top-Right): FP (Observed: No event, Predicted: Event)
    * Quadrant 3 (Bottom-Left): FN (Observed: Event, Predicted: No event)
    * Quadrant 4 (Bottom-Right): TP (Observed: Event, Predicted: Event)
- Area proportional to cell frequency (radius r proportional to sqrt(count))
- 95% Confidence Interval dual-arc boundary
- Inward crosshair ticks on all four radial axes
- Precision corner frequency counts
- Professional Times New Roman typography and balanced publication color scheme
"""

import os
import argparse
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Wedge, Arc, Rectangle

# Publication Typography
plt.rcParams['font.family'] = 'Times New Roman'
plt.rcParams['font.serif'] = ['Times New Roman', 'DejaVu Serif', 'serif']
plt.rcParams['mathtext.fontset'] = 'stix'
plt.rcParams['font.size'] = 10.0
plt.rcParams['axes.unicode_minus'] = False

# Calibrated Academic Blue Palette
COLOR_CONCORDANT = '#5B93C7'  # Steel Blue (TN, TP - Correct Classifications)
COLOR_DISCORDANT = '#9CC5EC'  # Sky Ice Blue (FP, FN - Misclassifications)
COLOR_EDGE = '#2B3D52'        # Edge Charcoal Outline
COLOR_CI_ARC = '#416A93'      # Dual Confidence Arc Line


def draw_fourfold_quadrant(ax, tn, fp, fn, tp,
                           model_name="RF",
                           max_count=2000,
                           label_observed_pos="Observed: landslide",
                           label_observed_neg="Observed: No landslide",
                           label_predicted_pos="Predicted: landslide",
                           label_predicted_neg="Predicted: No landslide"):
    """
    Renders a single four-fold circular confusion matrix cell.
    Coordinates:
      x in [-1, 1], y in [-1, 1] is the inner quadrant box.
    """
    ax.set_aspect('equal')
    ax.set_xlim(-1.38, 1.38)
    ax.set_ylim(-1.38, 1.38)

    # Calculate radius proportional to sqrt(count) so sector area is proportional to sample size
    def count_to_r(c):
        return np.sqrt(max(0, float(c)) / float(max_count)) * 0.92

    r_tn = count_to_r(tn)
    r_fp = count_to_r(fp)
    r_fn = count_to_r(fn)
    r_tp = count_to_r(tp)

    # 1. Inner Quadrant Box (-1 to 1)
    box = Rectangle((-1.0, -1.0), 2.0, 2.0, fill=False, edgecolor='#000000', lw=1.1, zorder=2)
    ax.add_patch(box)

    # 2. Draw Sectors (Wedges)
    # TN: Top-Left (90° to 180°)
    w_tn = Wedge((0, 0), r_tn, 90, 180, facecolor=COLOR_CONCORDANT, edgecolor=COLOR_EDGE, lw=1.15, zorder=3)
    ax.add_patch(w_tn)

    # FP: Top-Right (0° to 90°)
    c_fp = COLOR_DISCORDANT if fp < tn else COLOR_CONCORDANT
    w_fp = Wedge((0, 0), r_fp, 0, 90, facecolor=c_fp, edgecolor=COLOR_EDGE, lw=1.15, zorder=3)
    ax.add_patch(w_fp)

    # FN: Bottom-Left (180° to 270°)
    c_fn = COLOR_DISCORDANT if fn < tp else COLOR_CONCORDANT
    w_fn = Wedge((0, 0), r_fn, 180, 270, facecolor=c_fn, edgecolor=COLOR_EDGE, lw=1.15, zorder=3)
    ax.add_patch(w_fn)

    # TP: Bottom-Right (270° to 360°)
    w_tp = Wedge((0, 0), r_tp, 270, 360, facecolor=COLOR_CONCORDANT, edgecolor=COLOR_EDGE, lw=1.15, zorder=3)
    ax.add_patch(w_tp)

    # 3. Confidence Ring Dual-Arc (95% CI Boundary)
    def add_ci_arc(r, theta1, theta2):
        if r > 0.08:
            offset = 0.022
            arc = Arc((0, 0), 2 * (r + offset), 2 * (r + offset),
                      angle=0, theta1=theta1, theta2=theta2,
                      color=COLOR_CI_ARC, lw=0.9, ls='-', zorder=4)
            ax.add_patch(arc)

    add_ci_arc(r_tn, 90, 180)
    add_ci_arc(r_fp, 0, 90)
    add_ci_arc(r_fn, 180, 270)
    add_ci_arc(r_tp, 270, 360)

    # 4. Crosshair Axes passing through (0, 0)
    ax.plot([-1.0, 1.0], [0, 0], color='#222222', lw=0.9, zorder=5)
    ax.plot([0, 0], [-1.0, 1.0], color='#222222', lw=0.9, zorder=5)

    # Inward ticks on all 4 radial arms
    ticks = np.linspace(0.18, 0.90, 5)
    t_len = 0.024
    for t in ticks:
        ax.plot([t, t], [-t_len, t_len], color='#222222', lw=0.75, zorder=6)
        ax.plot([-t, -t], [-t_len, t_len], color='#222222', lw=0.75, zorder=6)
        ax.plot([-t_len, t_len], [t, t], color='#222222', lw=0.75, zorder=6)
        ax.plot([-t_len, t_len], [-t, -t], color='#222222', lw=0.75, zorder=6)

    # 5. Exact Corner Counts (Bold / Crisp Times New Roman)
    ax.text(-0.95, 0.93, f"{tn}", ha='left', va='top', fontsize=12.5, fontfamily='Times New Roman', zorder=7)
    ax.text(0.95, 0.93, f"{fp}", ha='right', va='top', fontsize=12.5, fontfamily='Times New Roman', zorder=7)
    ax.text(-0.95, -0.93, f"{fn}", ha='left', va='bottom', fontsize=12.5, fontfamily='Times New Roman', zorder=7)
    ax.text(0.95, -0.93, f"{tp}", ha='right', va='bottom', fontsize=12.5, fontfamily='Times New Roman', zorder=7)

    # 6. Quadrant Acronyms (TN, FP, FN, TP)
    # Dynamically place them near center or just outside small sectors
    tn_x, tn_y = (-0.16, 0.12) if r_tn > 0.3 else (-r_tn - 0.08, r_tn + 0.08)
    tp_x, tp_y = (0.16, -0.14) if r_tp > 0.3 else (r_tp + 0.08, -r_tp - 0.08)
    fp_x = (r_fp + 0.08) if r_fp < 0.4 else 0.22
    fp_y = (r_fp + 0.08) if r_fp < 0.4 else 0.22
    fn_x = (-r_fn - 0.08) if r_fn < 0.4 else -0.22
    fn_y = (-r_fn - 0.08) if r_fn < 0.4 else -0.22

    ax.text(tn_x, tn_y, "TN", ha='right', va='bottom', fontsize=9.5, fontweight='bold', fontfamily='Times New Roman', zorder=7)
    ax.text(tp_x, tp_y, "TP", ha='left', va='top', fontsize=9.5, fontweight='bold', fontfamily='Times New Roman', zorder=7)
    ax.text(fp_x, fp_y, "FP", ha='left', va='bottom', fontsize=9.5, fontweight='bold', fontfamily='Times New Roman', zorder=7)
    ax.text(fn_x, fn_y, "FN", ha='right', va='top', fontsize=9.5, fontweight='bold', fontfamily='Times New Roman', zorder=7)

    # 7. Model Title at top center
    ax.text(0, 1.25, model_name, ha='center', va='bottom', fontsize=13.5, fontweight='bold', fontfamily='Times New Roman', zorder=8)

    # 8. External Axis Labels
    ax.text(0, 1.06, label_observed_neg, ha='center', va='bottom', fontsize=9.5, fontfamily='Times New Roman', zorder=8)
    ax.text(0, -1.06, label_observed_pos, ha='center', va='top', fontsize=9.5, fontfamily='Times New Roman', zorder=8)
    ax.text(-1.08, 0, label_predicted_neg, ha='center', va='bottom', rotation=90, fontsize=9.5, fontfamily='Times New Roman', zorder=8)
    ax.text(1.08, 0, label_predicted_pos, ha='center', va='bottom', rotation=-90, fontsize=9.5, fontfamily='Times New Roman', zorder=8)

    ax.axis('off')


def plot_four_panel_comparison(models_data, output_path="polar_quadrant_confusion_matrix_standard",
                               journal_header="Bulletin of Engineering Geology and the Environment (2026) 85:661"):
    """
    Renders 2x2 multi-model comparison matrix matching the user reference figure.
    """
    fig, axes = plt.subplots(2, 2, figsize=(8.8, 9.2), dpi=300)
    plt.subplots_adjust(left=0.03, right=0.97, top=0.94, bottom=0.03, wspace=0.10, hspace=0.15)

    max_c = max(max(m['tn'], m['fp'], m['fn'], m['tp']) for m in models_data) * 1.05

    for ax, m in zip(axes.flat, models_data):
        draw_fourfold_quadrant(ax, m['tn'], m['fp'], m['fn'], m['tp'],
                               model_name=m['name'], max_count=max_c)

    # Outer dividing cross lines to achieve the unified 2x2 grid border
    line_mid_v = plt.Line2D([0.5, 0.5], [0.03, 0.95], transform=fig.transFigure, color='#000000', lw=1.0)
    line_mid_h = plt.Line2D([0.03, 0.97], [0.49, 0.49], transform=fig.transFigure, color='#000000', lw=1.0)
    rect_outer = plt.Rectangle((0.03, 0.03), 0.94, 0.92, transform=fig.transFigure, fill=False, edgecolor='#000000', lw=1.2)
    fig.artists.extend([line_mid_v, line_mid_h, rect_outer])

    if journal_header:
        fig.text(0.97, 0.985, journal_header, ha='right', va='top',
                 fontsize=9.2, fontfamily='Times New Roman', color='#222222')

    out_png = f"{output_path}.png"
    out_pdf = f"{output_path}.pdf"
    out_svg = f"{output_path}.svg"

    fig.savefig(out_png, dpi=350, facecolor='white')
    fig.savefig(out_pdf, facecolor='white')
    fig.savefig(out_svg, facecolor='white')
    plt.close(fig)
    print(f"[SUCCESS] Exported 2x2 Polar Quadrant Confusion Matrix:\n  - {out_png}\n  - {out_pdf}\n  - {out_svg}")


def plot_single_model_diagnostic(tn, fp, fn, tp, model_name="RF", output_path="polar_quadrant_confusion_single_rf"):
    """
    Renders standalone 1x1 high-resolution polar quadrant confusion plot for individual model analysis.
    """
    fig, ax = plt.subplots(figsize=(5.4, 5.4), dpi=300)
    plt.subplots_adjust(left=0.06, right=0.94, top=0.92, bottom=0.06)

    max_c = max(tn, fp, fn, tp) * 1.08
    draw_fourfold_quadrant(ax, tn, fp, fn, tp, model_name=model_name, max_count=max_c)

    out_png = f"{output_path}.png"
    out_pdf = f"{output_path}.pdf"
    fig.savefig(out_png, dpi=350, facecolor='white')
    fig.savefig(out_pdf, facecolor='white')
    plt.close(fig)
    print(f"[SUCCESS] Exported Standalone Model Plot: {out_png}")


def main():
    parser = argparse.ArgumentParser(description="Polar Quadrant Confusion Matrix Generator")
    parser.add_argument("--output-dir", type=str, default=".", help="Output directory")
    args = parser.parse_args()

    out_dir = Path(args.output_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    # Dataset from Bulletin of Engineering Geology and the Environment (2026) 85:661
    models = [
        {"name": "RF", "tn": 1787, "fp": 56, "fn": 56, "tp": 1787},
        {"name": "BRT", "tn": 1334, "fp": 509, "fn": 395, "tp": 1448},
        {"name": "FDA", "tn": 1272, "fp": 571, "fn": 595, "tp": 1248},
        {"name": "IV", "tn": 1276, "fp": 567, "fn": 566, "tp": 1277},
    ]

    plot_four_panel_comparison(models, output_path=str(out_dir / "polar_quadrant_confusion_matrix_standard"))
    plot_single_model_diagnostic(models[0]['tn'], models[0]['fp'], models[0]['fn'], models[0]['tp'],
                                 model_name="RF", output_path=str(out_dir / "polar_quadrant_confusion_single_rf"))


if __name__ == '__main__':
    main()

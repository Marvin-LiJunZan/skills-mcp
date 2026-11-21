"""
Reproduction script of Fig. 13 demonstrating the Grounded Academic Monochrome & Grayscale Style.
"""

import matplotlib.pyplot as plt
from matplotlib.ticker import AutoMinorLocator
import numpy as np
import os
import sys

# Ensure local import
sys.path.insert(0, os.path.dirname(__file__))
from monochrome_style import (
    apply_academic_monochrome_rc,
    setup_academic_box,
    add_dimension_annotation,
    MONOCHROME_MARKERS,
    OBSERVATION_STYLE,
    DETERMINATION_STYLE,
    THRESHOLD_RED_STYLE,
)

def generate_figure(output_path="fig13_reproduced.png"):
    apply_academic_monochrome_rc()

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(9.2, 4.0), dpi=300)

    # -------------------------------------------------------------
    # Panel (a): Ceiling temperature rise
    # -------------------------------------------------------------
    setup_academic_box(ax1)

    # X coordinates (discrete thermocouple locations)
    x = np.array([
        -3.0, -2.7, -2.4, -2.1, -1.8, -1.5, -1.2, -0.9, -0.6, -0.3,
        -0.05, 0.0, 0.05, 0.3, 0.6, 0.9, 1.2, 1.5, 1.8, 2.1, 2.4, 2.7, 3.0
    ])

    # Temperature rise profiles for different heat release rates (kW)
    def temp_profile(peak, decay_l, decay_r, base, noise_seed):
        np.random.seed(noise_seed)
        y = np.where(
            x <= 0,
            base + (peak - base) * np.exp(-abs(x) / decay_l),
            base + (peak - base) * np.exp(-abs(x) / decay_r),
        )
        # Small measurement fluctuation
        noise = np.random.normal(0, 10, size=len(x))
        return np.maximum(y + noise, base)

    cases = [
        {"kw": "175 kW", "marker": "s", "peak": 940, "inter_x": 1.49, "seed": 42, "decay_r": 1.75},
        {"kw": "150 kW", "marker": "o", "peak": 910, "inter_x": 1.09, "seed": 43, "decay_r": 1.35},
        {"kw": "125 kW", "marker": "^", "peak": 880, "inter_x": 0.83, "seed": 44, "decay_r": 1.10},
        {"kw": "100 kW", "marker": "d", "peak": 845, "inter_x": 0.82, "seed": 45, "decay_r": 1.05},
        {"kw": "75 kW",  "marker": "*", "peak": 810, "inter_x": 0.74, "seed": 46, "decay_r": 0.95},
    ]

    for c in cases:
        y_vals = temp_profile(c["peak"], 1.1, c["decay_r"], 120, c["seed"])
        ax1.plot(
            x,
            y_vals,
            color="#000000",
            linewidth=0.9,
            marker=c["marker"],
            markerfacecolor="#FFFFFF",
            markeredgecolor="#000000",
            markeredgewidth=0.9,
            markersize=5.0,
            label=c["kw"],
            zorder=3,
        )

    # Threshold line: 400 °C (Subtle crimson dash-dot line)
    ax1.axhline(400, **THRESHOLD_RED_STYLE, zorder=2)

    # Center vertical reference line at x = 0
    ax1.axvline(0, color="#888888", linewidth=0.8, linestyle="-", zorder=2)

    # Dimension boxes and arrows (CAD / Engineering dimensioning style)
    # Stacking from top (shortest distance) to bottom (longest distance)
    inter_info = [
        (0.74, 305, "0.74m"),
        (0.82, 245, "0.82m"),
        (0.83, 185, "0.83m"),
        (1.09, 125, "1.09m"),
        (1.49, 65,  "1.49m"),
    ]

    for x_i, y_i, lbl in inter_info:
        # Dropdown vertical dotted guide line from 400 down to bottom of dimension block
        ax1.plot([x_i, x_i], [45, 400], color="#555555", linestyle="--", linewidth=0.6, zorder=2)
        
        # Horizontal dimension line from x=0 to x_i with arrow at the tip
        ax1.annotate(
            "",
            xy=(x_i, y_i),
            xytext=(0, y_i),
            arrowprops=dict(
                arrowstyle="->",
                color="#000000",
                lw=0.7,
                mutation_scale=7,
            ),
            zorder=3,
        )
        # Centered white callout text box
        ax1.text(
            x_i * 0.45,
            y_i,
            lbl,
            ha="center",
            va="center",
            fontsize=7.8,
            fontfamily="Times New Roman",
            bbox=dict(boxstyle="square,pad=0.18", fc="#FFFFFF", ec="#000000", lw=0.6),
            zorder=4,
        )

    ax1.set_xlim(-3.0, 3.0)
    ax1.set_ylim(0, 1000)
    ax1.xaxis.set_minor_locator(AutoMinorLocator(2))
    ax1.yaxis.set_minor_locator(AutoMinorLocator(2))
    ax1.set_xlabel("Distance from fire source (m)", fontsize=9.5, labelpad=4)
    ax1.set_ylabel("Ceiling temperature rise (°C)", fontsize=9.5, labelpad=4)

    # In-panel subfigure title (top-left)
    ax1.text(0.03, 0.94, "(a) Ceiling temperature rise", transform=ax1.transAxes,
             fontsize=9.0, va="top", ha="left")

    # Legend in top-right
    ax1.legend(loc="upper right", frameon=True, fontsize=8.0, borderpad=0.4, labelspacing=0.3)

    # -------------------------------------------------------------
    # Panel (b): Fire spread distance
    # -------------------------------------------------------------
    setup_academic_box(ax2)

    case_names = ["N35", "N34", "N33", "N32", "N31"]
    x_indices = np.arange(len(case_names))

    # Observation data (solid black circles)
    obs_x = [1, 2, 3]  # N34, N33, N32
    obs_y = [1.20, 0.60, 0.60]

    # Determination from temperature rise curve (hollow circles)
    det_x = [0, 1, 2, 3, 4]  # N35, N34, N33, N32, N31
    det_y = [1.49, 1.09, 0.83, 0.82, 0.74]

    # Plot points
    ax2.scatter(
        obs_x, obs_y,
        marker=OBSERVATION_STYLE["marker"],
        c=OBSERVATION_STYLE["markerfacecolor"],
        edgecolors=OBSERVATION_STYLE["markeredgecolor"],
        s=45,
        linewidths=OBSERVATION_STYLE["markeredgewidth"],
        label="Observation",
        zorder=4,
    )

    ax2.scatter(
        det_x, det_y,
        marker=DETERMINATION_STYLE["marker"],
        c=DETERMINATION_STYLE["markerfacecolor"],
        edgecolors=DETERMINATION_STYLE["markeredgecolor"],
        s=45,
        linewidths=DETERMINATION_STYLE["markeredgewidth"],
        label="Determination from temperature rise curve",
        zorder=3,
    )

    ax2.set_xlim(-0.5, 4.5)
    ax2.set_ylim(0.0, 2.0)
    ax2.set_yticks([0.0, 0.4, 0.8, 1.2, 1.6, 2.0])
    ax2.yaxis.set_major_formatter(plt.FormatStrFormatter('%.1f'))
    ax2.yaxis.set_minor_locator(AutoMinorLocator(2))
    ax2.set_xticks(x_indices)
    ax2.set_xticklabels(case_names)
    ax2.set_xlabel("Case No.", fontsize=9.5, labelpad=4)
    ax2.set_ylabel("Fire spread distance (m)", fontsize=9.5, labelpad=4)

    # In-panel subfigure title (top-left)
    ax2.text(0.03, 0.94, "(b) Fire spread distance", transform=ax2.transAxes,
             fontsize=9.0, va="top", ha="left")

    # Legend in bottom-left
    ax2.legend(loc="lower left", frameon=False, fontsize=8.0, labelspacing=0.4)

    # Adjust layout
    plt.tight_layout(rect=[0, 0.08, 1, 1], w_pad=2.2)

    # Bottom subpanel subtitles (Centered below each panel)
    fig.text(0.28, 0.03, "(a) Ceiling temperature rise",
             ha="center", va="center", fontsize=9.5, color="#1A365D", fontfamily="Times New Roman")
    fig.text(0.76, 0.03, "(b) Comparison of the fire spread distance",
             ha="center", va="center", fontsize=9.5, color="#1A365D", fontfamily="Times New Roman")

    fig.savefig(output_path, dpi=300)
    plt.close(fig)
    print(f"Figure successfully saved to: {output_path}")

if __name__ == "__main__":
    generate_figure()

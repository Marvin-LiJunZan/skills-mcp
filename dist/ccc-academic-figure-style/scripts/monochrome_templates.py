"""
Ready-to-use Templates for Grounded Academic Monochrome Figures
==============================================================
Contains clean templates for:
1. Multi-curve line plot with distinct hollow markers & threshold accent
2. Experimental vs Predicted scatter plot (Observation ● vs Determination ○)
3. Monochrome bar chart with academic hatches
"""

import matplotlib.pyplot as plt
from matplotlib.ticker import AutoMinorLocator
import numpy as np
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
from monochrome_style import (
    apply_academic_monochrome_rc,
    setup_academic_box,
    add_dimension_annotation,
    MONOCHROME_MARKERS,
    OBSERVATION_STYLE,
    DETERMINATION_STYLE,
    THRESHOLD_RED_STYLE,
    GRAYSCALE_5,
)

def template_multi_curve_plot():
    """
    Template 1: Multi-curve with hollow markers + threshold line + dimension arrows
    """
    apply_academic_monochrome_rc()
    fig, ax = plt.subplots(figsize=(5.0, 4.0), dpi=300)
    setup_academic_box(ax)

    x = np.linspace(0, 10, 25)
    labels = ["Condition A", "Condition B", "Condition C", "Condition D"]

    for i, lbl in enumerate(labels):
        y = np.exp(-x / (2.0 + i * 0.8)) * 100
        ax.plot(
            x, y,
            color="#000000",
            linewidth=0.9,
            marker=MONOCHROME_MARKERS[i],
            markerfacecolor="#FFFFFF",
            markeredgecolor="#000000",
            markeredgewidth=0.9,
            markersize=5.2,
            label=lbl,
        )

    # Threshold line
    ax.axhline(50, **THRESHOLD_RED_STYLE)
    
    ax.set_xlabel("Time (min)")
    ax.set_ylabel("Normalized Response (%)")
    ax.xaxis.set_minor_locator(AutoMinorLocator(2))
    ax.yaxis.set_minor_locator(AutoMinorLocator(2))
    ax.legend(loc="upper right", frameon=True)
    fig.tight_layout()
    return fig, ax

def template_scatter_comparison():
    """
    Template 2: Observation (Solid ●) vs Determination/Model (Hollow ○)
    """
    apply_academic_monochrome_rc()
    fig, ax = plt.subplots(figsize=(5.0, 4.0), dpi=300)
    setup_academic_box(ax)

    cases = ["C1", "C2", "C3", "C4", "C5"]
    x = np.arange(len(cases))
    obs_y = [1.25, 0.95, 0.60, 0.45, 0.30]
    det_y = [1.20, 1.05, 0.65, 0.40, 0.35]

    ax.scatter(
        x, obs_y,
        marker=OBSERVATION_STYLE["marker"],
        c=OBSERVATION_STYLE["markerfacecolor"],
        edgecolors=OBSERVATION_STYLE["markeredgecolor"],
        s=45,
        label=OBSERVATION_STYLE["label"],
    )
    ax.scatter(
        x, det_y,
        marker=DETERMINATION_STYLE["marker"],
        c=DETERMINATION_STYLE["markerfacecolor"],
        edgecolors=DETERMINATION_STYLE["markeredgecolor"],
        linewidths=DETERMINATION_STYLE["markeredgewidth"],
        s=45,
        label=DETERMINATION_STYLE["label"],
    )

    ax.set_xticks(x)
    ax.set_xticklabels(cases)
    ax.set_xlabel("Specimen Code")
    ax.set_ylabel("Critical Distance (m)")
    ax.yaxis.set_minor_locator(AutoMinorLocator(2))
    ax.legend(loc="upper right", frameon=False)
    fig.tight_layout()
    return fig, ax

def template_monochrome_bar():
    """
    Template 3: Monochrome academic bar chart with hatch textures
    """
    apply_academic_monochrome_rc()
    fig, ax = plt.subplots(figsize=(5.0, 4.0), dpi=300)
    setup_academic_box(ax)

    categories = ["Group 1", "Group 2", "Group 3", "Group 4"]
    x = np.arange(len(categories))
    w = 0.35

    y_exp = [24.5, 31.2, 45.0, 52.3]
    y_num = [23.8, 33.0, 43.5, 54.1]

    # Bar with white fill + black hatch
    ax.bar(x - w/2, y_exp, width=w, color="white", edgecolor="black", linewidth=0.9, hatch="///", label="Experimental")
    ax.bar(x + w/2, y_num, width=w, color="#E0E0E0", edgecolor="black", linewidth=0.9, hatch="...", label="Numerical")

    ax.set_xticks(x)
    ax.set_xticklabels(categories)
    ax.set_ylabel("Compressive Strength (MPa)")
    ax.yaxis.set_minor_locator(AutoMinorLocator(2))
    ax.legend(loc="upper left", frameon=True)
    fig.tight_layout()
    return fig, ax

if __name__ == "__main__":
    print("Academic Monochrome Templates module loaded successfully.")

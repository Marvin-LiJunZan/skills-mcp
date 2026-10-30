"""
Demo: Publication-Grade Monochrome SHAP Second-Order Feature Interaction Network
Reproduces both the Single-Panel and Dual-Panel SHAP interaction chord networks
from real 1,305 railway tunnel geological sketch records (TB 10003-2016).
"""

import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from shap_interaction_network_style import plot_interaction_network_panel, apply_shap_network_rcparams

# Real empirical SHAP 2nd-order interaction matrices (N = 1,305 records, XGBoost TreeExplainer)
# Order of features: [FS, RS, UCS, WTH, FW, JS, WI]
FEAT_NAMES_EN = [
    'Face Stability\n(FS)',
    'Cavity Stability\n(RS)',
    'Rock Strength\n(UCS)',
    'Weathering\n(WTH)',
    'Fracture Width\n(FW)',
    'Joint Shape\n(JS)',
    'Water Inflow\n(WI)'
]

# 1. Global Multi-Class (Grades II-V) Mean Absolute Interaction Matrix
GLOBAL_INTER_MATRIX = np.array([
    [4.1704, 0.7016, 0.2584, 0.2286, 0.4533, 0.1304, 0.0882],
    [0.7016, 5.1906, 0.3716, 0.2238, 0.2735, 0.4150, 0.1237],
    [0.2584, 0.3716, 2.0609, 0.2072, 0.1585, 0.1231, 0.0725],
    [0.2286, 0.2238, 0.2072, 0.8005, 0.2007, 0.1400, 0.0684],
    [0.4533, 0.2735, 0.1585, 0.2007, 1.6908, 0.2191, 0.0987],
    [0.1304, 0.4150, 0.1231, 0.1400, 0.2191, 1.6626, 0.0110],
    [0.0882, 0.1237, 0.0725, 0.0684, 0.0987, 0.0110, 0.5425],
])

# 2. Grade II-III Boundary Subspace Interaction Matrix
BOUNDARY_INTER_MATRIX = np.array([
    [2.3338, 0.7131, 0.2923, 0.1180, 0.4494, 0.0970, 0.0879],
    [0.7131, 4.3719, 0.3125, 0.1489, 0.2188, 0.6774, 0.0913],
    [0.2923, 0.3125, 1.8726, 0.2665, 0.1157, 0.0970, 0.0566],
    [0.1180, 0.1489, 0.2665, 1.2535, 0.1292, 0.1322, 0.1302],
    [0.4494, 0.2188, 0.1157, 0.1292, 2.0118, 0.2896, 0.1802],
    [0.0970, 0.6774, 0.0970, 0.1322, 0.2896, 2.4046, 0.0052],
    [0.0879, 0.0913, 0.0566, 0.1302, 0.1802, 0.0052, 0.5204],
])


def main():
    apply_shap_network_rcparams()

    # 1. Single-Panel Figure
    fig1, ax1 = plt.subplots(figsize=(7.6, 7.6), dpi=300)
    fig1.patch.set_facecolor('white')
    plot_interaction_network_panel(
        ax1, GLOBAL_INTER_MATRIX, FEAT_NAMES_EN,
        title_main="(a) SHAP Feature Interaction Network",
        title_sub="(Model: XGBoost)"
    )
    fig1.savefig("demo_shap_interaction_network_single.png", bbox_inches='tight', dpi=300)
    fig1.savefig("demo_shap_interaction_network_single.pdf", bbox_inches='tight')
    plt.close(fig1)

    # 2. Dual-Panel Figure
    fig2, (ax_a, ax_b) = plt.subplots(1, 2, figsize=(15.0, 7.6), dpi=300)
    fig2.patch.set_facecolor('white')
    plt.subplots_adjust(wspace=0.08)
    plot_interaction_network_panel(
        ax_a, GLOBAL_INTER_MATRIX, FEAT_NAMES_EN,
        title_main="(a) Global SHAP Interaction Network",
        title_sub="(Model: XGBoost, All Grades II–V)"
    )
    plot_interaction_network_panel(
        ax_b, BOUNDARY_INTER_MATRIX, FEAT_NAMES_EN,
        title_main="(b) Grade II–III Boundary Interaction Network",
        title_sub="(Model: XGBoost, Rare Hard Rock Subspace)"
    )
    fig2.savefig("demo_shap_interaction_network_dual.png", bbox_inches='tight', dpi=300)
    fig2.savefig("demo_shap_interaction_network_dual.pdf", bbox_inches='tight')
    plt.close(fig2)
    print("Generated demo_shap_interaction_network_single & dual (.png/.pdf).")


if __name__ == "__main__":
    main()

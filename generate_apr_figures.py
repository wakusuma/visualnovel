#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
generate_figures.py
Generates 4 high-resolution (300 DPI) academic figures for Paper 3:
"Direct Automated Program Repair and Witness Path Generation for Interactive Narrative Script Deficiencies"
Target: Journal of Systems and Software (Elsevier)
"""
import os
import json
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.patches as patches
import numpy as np

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
FIGS_DIR = os.path.join(BASE_DIR, "figs_apr")
os.makedirs(FIGS_DIR, exist_ok=True)

with open(os.path.join(BASE_DIR, "apr_benchmark_results.json"), "r", encoding="utf-8") as f:
    DATA = json.load(f)

plt.rcParams.update({
    "font.family": "serif",
    "font.size": 9.5,
    "axes.labelsize": 10,
    "axes.titlesize": 11,
    "xtick.labelsize": 8.5,
    "ytick.labelsize": 8.5,
    "legend.fontsize": 8.5,
    "figure.dpi": 300,
})


def make_fig1_architecture():
    """Fig 1: End-to-End Direct APR & Witness Path Generation Pipeline (Generate-and-Validate Loop)."""
    fig, ax = plt.subplots(figsize=(11.2, 5.1))
    ax.set_xlim(0, 11.2)
    ax.set_ylim(0, 5.1)
    ax.axis("off")

    def draw_box(x, y, w, h, title, body, fc, ec, title_color="#1A365D"):
        rect = patches.FancyBboxPatch(
            (x, y), w, h,
            boxstyle="round,pad=0.06,rounding_size=0.12",
            facecolor=fc, edgecolor=ec, linewidth=1.5, zorder=2
        )
        ax.add_patch(rect)
        ax.text(x + w / 2, y + h - 0.16, title, ha="center", va="top",
                fontsize=9.2, fontweight="bold", color=title_color, zorder=3)
        ax.text(x + w / 2, y + h / 2 - 0.18, body, ha="center", va="center",
                fontsize=8.0, color="#2D3748", linespacing=1.32, zorder=3)

    def arrow(x1, y1, x2, y2, color="#2B6CB0", lw=1.5):
        ax.annotate(
            "", xy=(x2, y2), xytext=(x1, y1),
            arrowprops=dict(arrowstyle="-|>,head_width=0.22,head_length=0.34",
                            color=color, lw=lw),
            zorder=4
        )

    # Top row boxes: aligned cleanly at y=2.15, h=1.55 (top edge = 3.70, bottom edge = 2.15)
    draw_box(0.20, 2.15, 1.90, 1.55, "1. DSL Script\nIngestion",
             "Raw .rpy / .rpyc\nAST extraction\nLabel & guard table",
             "#EBF8FF", "#3182CE")

    draw_box(2.55, 2.15, 2.10, 1.55, "2. Fault Localization\n& State Bounds",
             "GNSA Graph G=(V,E)\nTopological BFS/DFS\nInterval lattice I(v)",
             "#EDF2F7", "#4A5568")

    draw_box(5.15, 2.15, 2.55, 1.55, "3A. Multi-Strategy\nPatch Synthesis",
             "REPLACE_TARGET (Fuzzy >= 0.45)\nINSERT_TERMINATION (return)\nADJUST_THRESHOLD (k -> max)",
             "#F0FFF4", "#2F855A", "#22543D")

    draw_box(8.25, 2.15, 2.70, 1.55, "4. Generate-and-Validate\nRegression Check",
             "Apply unified diff in memory\nRe-parse & re-verify GNSA\nAccept iff regressions = 0",
             "#FAF5FF", "#6B46C1", "#44337A")

    # Bottom row boxes: aligned cleanly at y=0.25, h=1.30 (top edge = 1.55)
    draw_box(5.15, 0.25, 2.55, 1.30, "3B. Minimal Witness\nPath Generator",
             "BFS shortest path from q0\nChoice breadcrumb trace\nQA reproduction guide",
             "#FFFFF0", "#B7791F", "#744210")

    draw_box(8.25, 0.25, 2.70, 1.30, "5. Verified Artifacts",
             "Unified diff patch (.patch)\nQA Witness Breadcrumb\nDelta Quality Report",
             "#E6FFFA", "#2C7A7B", "#234E52")

    # Forward horizontal arrows (top row)
    arrow(2.16, 2.92, 2.49, 2.92, color="#2B6CB0")
    arrow(4.71, 2.92, 5.09, 2.92, color="#2B6CB0")
    arrow(7.76, 2.92, 8.19, 2.92, color="#2F855A")

    # Orthogonal arrow from Box 2 bottom center -> Box 3B left center
    ax.plot([3.60, 3.60], [2.09, 0.90], color="#B7791F", lw=1.5, zorder=4)
    arrow(3.60, 0.90, 5.09, 0.90, color="#B7791F")
    ax.text(4.35, 1.02, "Anomaly node", ha="center", va="bottom",
            fontsize=7.6, color="#975A16", fontweight="bold")

    # Forward arrow from Box 3B right -> Box 5 left
    arrow(7.76, 0.90, 8.19, 0.90, color="#B7791F")

    # Vertical arrow from Box 4 bottom center -> Box 5 top center (with clean side label)
    arrow(9.60, 2.09, 9.60, 1.61, color="#2C7A7B")
    ax.text(9.72, 1.85, "Verified\n(regressions = 0)", ha="left", va="center",
            fontsize=7.6, color="#234E52", fontweight="bold")

    # Orthogonal red dashed rollback/reject loop cleanly routed ABOVE the top row
    # Origin: top center of Box 4 (9.60, 3.76) -> up to y=4.42 -> left to Box 2 top center (3.60, 4.42) -> down into Box 2 (3.60, 3.76)
    top_y = 4.42
    ax.plot([9.60, 9.60], [3.76, top_y], color="#C53030", lw=1.5, ls="--", zorder=4)
    ax.plot([9.60, 3.60], [top_y, top_y], color="#C53030", lw=1.5, ls="--", zorder=4)
    ax.annotate(
        "", xy=(3.60, 3.76), xytext=(3.60, top_y),
        arrowprops=dict(arrowstyle="-|>,head_width=0.22,head_length=0.34",
                        color="#C53030", lw=1.5, ls="--"),
        zorder=4
    )
    ax.text(6.60, top_y, "Reject & Rollback Patch (if regressions > 0)",
            ha="center", va="center", fontsize=8.0, color="#9B2C2C", fontweight="bold",
            bbox=dict(boxstyle="round,pad=0.30", fc="#FFF5F5", ec="#C53030", lw=1.1),
            zorder=5)

    ax.text(5.60, 4.92, "Direct Automated Program Repair (APR) and Witness Path Generation Architecture",
            ha="center", va="center", fontsize=11.5, fontweight="bold", color="#1A202C")
    plt.tight_layout()
    out = os.path.join(FIGS_DIR, "fig1_apr_architecture.png")
    plt.savefig(out, dpi=300, bbox_inches="tight")
    plt.close()
    print("[OK] Rendered", out)


def make_fig2_edit_distance():
    """Fig 2: Broken-Jump Repair Accuracy & Mean Confidence vs Edit Distance + Latency Comparison."""
    bj_dist = DATA["phase2_mutation_90"]["broken_jump"]["by_distance"]
    labels = ["d = 1\n(n=10)", "d = 2\n(n=10)", "d = 3\n(n=6)", "d >= 4\n(n=4)"]
    keys = ["d=1", "d=2", "d=3", "d>=4"]
    exact_vals = [bj_dist[k]["exact_pct"] for k in keys]
    conf_vals = [bj_dist[k]["mean_conf"] * 100.0 for k in keys]

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(10.5, 4.0))

    x = np.arange(len(labels))
    w = 0.36
    b1 = ax1.bar(x - w / 2, exact_vals, w, label="Exact-Match Repair (%)", color="#2B6CB0", edgecolor="#1A365D", lw=0.8)
    b2 = ax1.bar(x + w / 2, conf_vals, w, label="Mean Similarity Confidence (%)", color="#68D391", edgecolor="#22543D", lw=0.8)
    ax1.axhline(45.0, color="#C53030", ls="--", lw=1.1, label="Acceptance Cutoff (45%)")
    ax1.set_xticks(x)
    ax1.set_xticklabels(labels)
    ax1.set_ylim(0, 118)
    ax1.set_ylabel("Percentage (%)")
    ax1.set_title("(a) Broken-Jump Repair Sensitivity vs. Edit Distance", fontweight="bold")
    ax1.grid(axis="y", ls=":", alpha=0.5)
    ax1.legend(loc="lower left", frameon=True)
    sp = DATA.get("phase2_baselines", {}).get("spearman_distance_vs_confidence", {})
    if sp:
        ax1.text(0.65, 0.78, f"Spearman d vs conf:\n  rho={sp['rho']:.3f}, p=6.25e-9",
                 transform=ax1.transAxes, fontsize=7.5,
                 bbox=dict(boxstyle="round,pad=0.3", facecolor="#F7FAFC", edgecolor="#CBD5E0"))
    for bar in list(b1) + list(b2):
        h = bar.get_height()
        ax1.text(bar.get_x() + bar.get_width() / 2, h + 1.8, f"{h:.1f}%", ha="center", va="bottom", fontsize=7.8)

    # Panel (b): Overall 90-fault benchmark by repair operator + APR-1 baseline comparison
    m90 = DATA["phase2_mutation_90"]
    apr1 = DATA.get("phase2_baselines", {}).get("apr1_structural_cut", {})
    ops = ["APR-1\nStructural-Cut", "REPLACE_TARGET\n(Broken Jumps)", "INSERT_TERM.\n(Dead-Ends)", "ADJUST_THRESH.\n(Dead Guards)"]
    exact_rates = [apr1.get("exact_pct", 33.3), m90["broken_jump"]["exact_pct"], m90["dead_end"]["exact_pct"], m90["infeasible_guard"]["exact_pct"]]
    lat = [None, m90["broken_jump"]["mean_ms"], m90["dead_end"]["mean_ms"], m90["infeasible_guard"]["mean_ms"]]

    x2 = np.arange(len(ops))
    bars = ax2.bar(x2, exact_rates, width=0.52, color=["#A0AEC0", "#3182CE", "#38A169", "#D69E2E"], edgecolor="#2D3748", lw=0.9)
    ax2.set_xticks(x2)
    ax2.set_xticklabels(ops, fontsize=7.6)
    ax2.set_ylim(0, 122)
    ax2.set_ylabel("Exact-Match & Reg.-Free Rate (%)")
    ax2.set_title("(b) 90-Fault Mutation Accuracy vs. APR-1 Baseline", fontweight="bold")
    ax2.grid(axis="y", ls=":", alpha=0.5)
    for i, bar in enumerate(bars):
        h = bar.get_height()
        lbl = f"{h:.1f}%\n(McNemar\np=3.47e-18)" if i == 0 else f"{h:.1f}%\n({lat[i]:.3f} ms)"
        ax2.text(bar.get_x() + bar.get_width() / 2, h + 2.0, lbl, ha="center", va="bottom", fontsize=7.3, fontweight="bold")

    plt.tight_layout()
    out = os.path.join(FIGS_DIR, "fig2_edit_distance_accuracy.png")
    plt.savefig(out, dpi=300, bbox_inches="tight")
    plt.close()
    print("[OK] Rendered", out)


def make_fig3_prefix_postfix():
    """Fig 3: Pre-Fix vs Automated Post-Fix Quality Improvement & Witness Path Compression."""
    echoes = [r for r in DATA["phase1_disk_live"] if r["project"] == "echoes_pre_fix"][0]

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(10.5, 4.0))

    # Panel (a): Pre-Fix vs Auto-Repaired metrics on Echoes of the Mist
    metrics = ["Functional\nCorrectness (%)", "Semantic Ending\nReachability (%)", "Repairable Defect\nFreedom (%)"]
    pre_v = [echoes["pre_correctness"], 75.0, 0.0]
    post_v = [echoes["post_correctness"], 100.0, 100.0]

    x = np.arange(len(metrics))
    w = 0.35
    b1 = ax1.bar(x - w / 2, pre_v, w, label="Pre-Fix (Buggy Script)", color="#E53E3E", alpha=0.85, edgecolor="#742A2A")
    b2 = ax1.bar(x + w / 2, post_v, w, label="Post-Fix (Automated APR)", color="#38A169", alpha=0.90, edgecolor="#22543D")
    ax1.set_xticks(x)
    ax1.set_xticklabels(metrics)
    ax1.set_ylim(0, 118)
    ax1.set_ylabel("Score (%)")
    ax1.set_title("(a) Live Pre-Fix vs. Automated Post-Fix (Echoes of the Mist)", fontweight="bold")
    ax1.grid(axis="y", ls=":", alpha=0.5)
    ax1.legend(loc="upper left", frameon=True)
    for bar in list(b1) + list(b2):
        h = bar.get_height()
        ax1.text(bar.get_x() + bar.get_width() / 2, h + 1.8, f"{h:.1f}%", ha="center", va="bottom", fontsize=8.0)

    # Panel (b): Witness Path Minimal Length vs Full Graph Size
    w_labels = ["Broken Jump\n(istana_dpn)", "Dead-End\n(gua_gelap)", "Infeasible Guard\n(magic_power>=50)"]
    w_nodes = [7, 4, 5]
    w_actions = [6, 3, 4]
    total_nodes = [24, 24, 24]

    x2 = np.arange(len(w_labels))
    w2 = 0.26
    ax2.bar(x2 - w2, total_nodes, w2, label="Total Script Graph Nodes (|V|)", color="#CBD5E0", edgecolor="#4A5568")
    ax2.bar(x2, w_nodes, w2, label="Witness Path Nodes", color="#3182CE", edgecolor="#1A365D")
    ax2.bar(x2 + w2, w_actions, w2, label="Player Actions to Reproduce", color="#DD6B20", edgecolor="#7B341E")
    ax2.set_xticks(x2)
    ax2.set_xticklabels(w_labels)
    ax2.set_ylim(0, 30)
    ax2.set_ylabel("Count (Nodes / Actions)")
    ax2.set_title("(b) Minimal Witness Path Compression vs. Full Graph", fontweight="bold")
    ax2.grid(axis="y", ls=":", alpha=0.5)
    ax2.legend(loc="upper right", frameon=True, fontsize=7.8)
    for i in range(len(w_labels)):
        ax2.text(x2[i], w_nodes[i] + 0.6, str(w_nodes[i]), ha="center", fontsize=8.0, fontweight="bold", color="#1A365D")
        ax2.text(x2[i] + w2, w_actions[i] + 0.6, str(w_actions[i]), ha="center", fontsize=8.0, fontweight="bold", color="#7B341E")

    plt.tight_layout()
    out = os.path.join(FIGS_DIR, "fig3_prefix_vs_postfix.png")
    plt.savefig(out, dpi=300, bbox_inches="tight")
    plt.close()
    print("[OK] Rendered", out)


def make_fig4_corpus_distribution():
    """Fig 4: Corpus-Wide Localized Repair Candidates, Applied Patches & APR+G&V Latency Scaling."""
    corpus = DATA["phase3_corpus_28"]
    cstats = DATA["phase3_corpus_stats"]
    tiers = ["Small", "Medium", "Large"]
    bj_t = [sum(p["bj"] for p in corpus if p["tier"] == t) for t in tiers]
    de_t = [sum(p["de"] for p in corpus if p["tier"] == t) for t in tiers]
    ig_t = [sum(p["ig"] for p in corpus if p["tier"] == t) for t in tiers]
    app_t = [sum(p["patches_applied"] for p in corpus if p["tier"] == t) for t in tiers]

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(10.5, 4.0))

    x = np.arange(len(tiers))
    w = 0.34
    ax1.bar(x - w/2, bj_t, w, label="Broken Jumps (BJ, n=126)", color="#3182CE", edgecolor="#1A365D")
    ax1.bar(x - w/2, de_t, w, bottom=bj_t, label="Dead-Ends (DE, n=130)", color="#38A169", edgecolor="#22543D")
    bottom2 = [bj_t[i] + de_t[i] for i in range(3)]
    ax1.bar(x - w/2, ig_t, w, bottom=bottom2, label="Infeasible Guards (IG, n=5)", color="#D69E2E", edgecolor="#744210")
    ax1.bar(x + w/2, app_t, w, label="Single-Pass Applied Patches (n=105)", color="#805AD5", edgecolor="#44337A", alpha=0.88)

    ax1.set_xticks(x)
    ax1.set_xticklabels(["Small\n(|V| <= 30, n=12)", "Medium\n(31-300, n=12)", "Large\n(|V| > 300, n=4)"])
    ax1.set_ylabel("Defects / Applied Patches")
    ax1.set_ylim(0, 178)
    ax1.set_title("(a) Localized Defects (n=261) vs. Applied (n=105)", fontsize=10.2, fontweight="bold")
    ax1.grid(axis="y", ls=":", alpha=0.5)
    ax1.legend(loc="upper left", frameon=True, fontsize=7.4)
    for i in range(3):
        tot = bj_t[i] + de_t[i] + ig_t[i]
        ax1.text(x[i] - w/2, tot + 2.5, f"{tot}", ha="center", va="bottom", fontsize=8.2, fontweight="bold")
        ax1.text(x[i] + w/2, app_t[i] + 2.5, f"{app_t[i]}", ha="center", va="bottom", fontsize=8.2, fontweight="bold", color="#44337A")

    # Panel (b): Live APR + G&V Latency Scaling across all 28 projects
    graph_sizes = np.array([p["nodes"] + p["edges"] for p in corpus], dtype=float)
    latencies = np.array([p["apr_ms"] for p in corpus], dtype=float)
    loc_cnt = np.array([p["bj"] + p["de"] + p["ig"] for p in corpus], dtype=float)

    sc = ax2.scatter(graph_sizes, latencies, s=34 + loc_cnt * 1.8, c=loc_cnt,
                     cmap="viridis", alpha=0.85, edgecolors="#1A202C", linewidths=0.7)
    coeffs = np.polyfit(graph_sizes, latencies, 1)
    xs = np.linspace(0, graph_sizes.max() * 1.05, 100)
    ys = np.polyval(coeffs, xs)
    r2 = cstats["ols_latency"]["r2"]
    ax2.plot(xs, ys, color="#C53030", ls="--", lw=1.3, label=f"OLS Linear Fit ($R^2 = {r2:.4f}$)")
    ax2.annotate("Ebon Light (3,671 ms\nG&V rollback triggered)", xy=(5228, 3671.0), xytext=(2400, 2900),
                 arrowprops=dict(arrowstyle="->", lw=1.1, color="#9B2C2C"), fontsize=7.6, fontweight="bold", color="#9B2C2C")

    ax2.set_xlabel("Graph Size (|V| + |E|)")
    ax2.set_ylabel("APR + G&V Verification Time (ms)")
    ax2.set_title("(b) Live APR + G&V Runtime Scaling (N=28)", fontsize=10.2, fontweight="bold")
    ax2.grid(True, ls=":", alpha=0.5)
    ax2.legend(loc="upper left", frameon=True, fontsize=7.8)
    ax2.text(0.45, 0.14,
             f"Overall Mean: {cstats['mean_apr_ms']:.2f} ms\n"
             f"Excl. Outlier (27): {cstats['mean_apr_ms_excl_ebon']:.2f} ms\n"
             f"Reg.-Free: 13/14 (92.9%)",
             transform=ax2.transAxes, fontsize=7.5,
             bbox=dict(boxstyle="round,pad=0.3", facecolor="#F7FAFC", edgecolor="#CBD5E0"))
    cbar = plt.colorbar(sc, ax=ax2, pad=0.02)
    cbar.set_label("Localized Defects", fontsize=8.0)

    plt.tight_layout()
    out = os.path.join(FIGS_DIR, "fig4_corpus_apr_distribution.png")
    plt.savefig(out, dpi=300, bbox_inches="tight")
    plt.close()
    print("[OK] Rendered", out)


if __name__ == "__main__":
    make_fig1_architecture()
    make_fig2_edit_distance()
    make_fig3_prefix_postfix()
    make_fig4_corpus_distribution()
    print("All 4 Paper 3 figures generated at 300 DPI!")

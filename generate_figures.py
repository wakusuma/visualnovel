# -*- coding: utf-8 -*-
"""
generate_figures.py
Generates high-resolution academic publication figures for Paper 2:
Target: Journal of Computer Languages (Elsevier, Scopus Q2)
"""
import json
import os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.patches as patches
import numpy as np
from scipy import stats

OUTPUT_DIR = os.path.join(os.path.dirname(__file__), "figs")
os.makedirs(OUTPUT_DIR, exist_ok=True)

# Set global matplotlib parameters for Elsevier style
plt.rcParams.update({
    "font.family": "serif",
    "font.size": 10,
    "axes.labelsize": 11,
    "axes.titlesize": 12,
    "xtick.labelsize": 9,
    "ytick.labelsize": 9,
    "legend.fontsize": 9,
    "figure.titlesize": 13,
    "mathtext.fontset": "cm",
    "lines.linewidth": 1.8,
    "figure.dpi": 300
})

# ==============================================================================
# FIGURE 1: THE FALSE REACHABILITY PROBLEM CONCEPTUAL COMPARISON
# ==============================================================================
def plot_fig1():
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11, 5.2), dpi=300)
    fig.suptitle("The False Reachability Problem in Narrative Control Flow Graphs", fontsize=13, fontweight="bold", y=0.98)

    # Left: (a) Topological CFG Analysis (Paper 1)
    ax1.set_title("(a) Topological CFG Traversal (Static Graph)\nReport: 100% Reachable (Ending Coverage = 4/4)", fontsize=10.5, pad=10, color="#1A365D", fontweight="bold")
    ax1.set_xlim(0, 10)
    ax1.set_ylim(0, 10)
    ax1.axis("off")

    # Nodes
    box_kw = dict(boxstyle="round,pad=0.4", fc="#E2E8F0", ec="#4A5568", lw=1.5)
    start_kw = dict(boxstyle="round,pad=0.4", fc="#C6F6D5", ec="#22543D", lw=1.5)
    ending_kw = dict(boxstyle="round,pad=0.4", fc="#BEE3F8", ec="#2B6CB0", lw=1.5)
    false_end_kw = dict(boxstyle="round,pad=0.4", fc="#FED7D7", ec="#C53030", lw=1.5)

    ax1.text(5, 9.0, "start\n(Label)", ha="center", va="center", bbox=start_kw, fontsize=9.5)
    ax1.text(3, 6.8, "forest_fork\n(Choice)", ha="center", va="center", bbox=box_kw, fontsize=9)
    ax1.text(7, 6.8, "castle_gate\n(Choice)", ha="center", va="center", bbox=box_kw, fontsize=9)
    ax1.text(3, 4.2, "hidden_cave\n$magic\\_power += 0", ha="center", va="center", bbox=box_kw, fontsize=9)
    
    # Endings
    ax1.text(1.2, 1.8, "Ending 1\n(Normal)", ha="center", va="center", bbox=ending_kw, fontsize=8.5)
    ax1.text(4.0, 1.8, "Ending 2\n(Good)", ha="center", va="center", bbox=ending_kw, fontsize=8.5)
    ax1.text(6.8, 1.8, "Ending 3\n(Tragic)", ha="center", va="center", bbox=ending_kw, fontsize=8.5)
    ax1.text(9.0, 1.8, "Secret Ending\n(True Ending)", ha="center", va="center", bbox=false_end_kw, fontsize=8.5)

    # Edges
    arrow_kw = dict(arrowstyle="->", lw=1.4, color="#4A5568")
    ax1.annotate("", xy=(3.3, 7.3), xytext=(4.7, 8.6), arrowprops=arrow_kw)
    ax1.annotate("", xy=(6.7, 7.3), xytext=(5.3, 8.6), arrowprops=arrow_kw)
    ax1.annotate("", xy=(3.0, 4.8), xytext=(3.0, 6.3), arrowprops=arrow_kw)
    ax1.annotate("", xy=(1.5, 2.3), xytext=(2.7, 3.7), arrowprops=arrow_kw)
    ax1.annotate("", xy=(3.8, 2.3), xytext=(3.3, 3.7), arrowprops=arrow_kw)
    ax1.annotate("", xy=(6.8, 2.3), xytext=(7.0, 6.3), arrowprops=arrow_kw)

    # Edge to secret ending
    edge_green = dict(arrowstyle="->", lw=2.0, color="#2F855A")
    ax1.annotate("", xy=(8.7, 2.3), xytext=(4.0, 4.0), arrowprops=edge_green)
    ax1.text(6.8, 3.5, "edge exists in CFG\n[guard: magic >= 50]", ha="center", va="center", fontsize=8, color="#22543D", fontweight="bold", bbox=dict(boxstyle="square,pad=0.2", fc="#F0FFF4", ec="#9AE6B4"))
    
    # Banner
    ax1.text(5, 0.4, "FALSE POSITIVE:\nGraph traversal marks Secret Ending as 'REACHABLE'\nbecause a directed path exists in the topological graph.", ha="center", va="center", fontsize=8.5, color="#742A2A", bbox=dict(boxstyle="round,pad=0.4", fc="#FFF5F5", ec="#FEB2B2", lw=1.2))

    # Right: (b) State-Aware Semantic Evaluation (Paper 2)
    ax2.set_title("(b) State-Aware Semantic Path Evaluation (This Work)\nReport: Infeasible Guard Detected (True Endings = 3/4)", fontsize=10.5, pad=10, color="#742A2A", fontweight="bold")
    ax2.set_xlim(0, 10)
    ax2.set_ylim(0, 10)
    ax2.axis("off")

    ax2.text(5, 9.0, "start\n$\\mathcal{I}(magic) = [0, 0]$", ha="center", va="center", bbox=start_kw, fontsize=9.5)
    ax2.text(3, 6.8, "forest_fork\n$\\mathcal{I}(magic) = [0, 0]$", ha="center", va="center", bbox=box_kw, fontsize=9)
    ax2.text(7, 6.8, "castle_gate\n$\\mathcal{I}(magic) = [0, 0]$", ha="center", va="center", bbox=box_kw, fontsize=9)
    ax2.text(3, 4.2, "hidden_cave\n$\\lambda_{\\max}(magic) = 0$", ha="center", va="center", bbox=box_kw, fontsize=9)

    ax2.text(1.2, 1.8, "Ending 1\n$\\checkmark$ FEASIBLE", ha="center", va="center", bbox=ending_kw, fontsize=8.5)
    ax2.text(4.0, 1.8, "Ending 2\n$\\checkmark$ FEASIBLE", ha="center", va="center", bbox=ending_kw, fontsize=8.5)
    ax2.text(6.8, 1.8, "Ending 3\n$\\checkmark$ FEASIBLE", ha="center", va="center", bbox=ending_kw, fontsize=8.5)
    
    dead_end_kw = dict(boxstyle="round,pad=0.4", fc="#CBD5E0", ec="#718096", lw=1.5, ls="--")
    ax2.text(9.0, 1.8, "Secret Ending\n$\\times$ UNREACHABLE\n(FRR = 25.0%)", ha="center", va="center", bbox=dead_end_kw, fontsize=8.5)

    ax2.annotate("", xy=(3.3, 7.3), xytext=(4.7, 8.6), arrowprops=arrow_kw)
    ax2.annotate("", xy=(6.7, 7.3), xytext=(5.3, 8.6), arrowprops=arrow_kw)
    ax2.annotate("", xy=(3.0, 4.8), xytext=(3.0, 6.3), arrowprops=arrow_kw)
    ax2.annotate("", xy=(1.5, 2.3), xytext=(2.7, 3.7), arrowprops=arrow_kw)
    ax2.annotate("", xy=(3.8, 2.3), xytext=(3.3, 3.7), arrowprops=arrow_kw)
    ax2.annotate("", xy=(6.8, 2.3), xytext=(7.0, 6.3), arrowprops=arrow_kw)

    # Infeasible edge
    infeas_edge = dict(arrowstyle="->", lw=2.0, color="#E53E3E", ls="--")
    ax2.annotate("", xy=(8.7, 2.3), xytext=(4.0, 4.0), arrowprops=infeas_edge)
    ax2.text(6.8, 3.5, "GUARD INFEASIBLE!\n$\\lambda_{\\max}(0) < 50$\nPruned by Evaluator", ha="center", va="center", fontsize=8, color="#9B2C2C", fontweight="bold", bbox=dict(boxstyle="square,pad=0.2", fc="#FFF5F5", ec="#FEB2B2"))

    ax2.text(5, 0.4, "SOUND VERIFICATION:\nSemantic evaluator tracks variable intervals, flags impossible condition,\nand reports False Reachability Rate = 25.0% without state explosion.", ha="center", va="center", fontsize=8.5, color="#1A365D", bbox=dict(boxstyle="round,pad=0.4", fc="#EBF8FF", ec="#90CDF4", lw=1.2))

    plt.tight_layout()
    out_file = os.path.join(OUTPUT_DIR, "fig1_false_reachability_concept.png")
    plt.savefig(out_file, dpi=300)
    plt.close()
    print(f"[OK] Rendered Figure 1: {out_file}")

# ==============================================================================
# FIGURE 2: ABSTRACT INTERPRETATION INTERVAL LATTICE & TRANSFER FUNCTION
# ==============================================================================
def plot_fig2():
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11, 4.8), dpi=300)
    fig.suptitle("Interval Abstract Interpretation Domain and Path Transfer Operator", fontsize=13, fontweight="bold", y=0.98)

    # Left: (a) Interval Lattice Structure
    ax1.set_title("(a) Complete Interval Lattice $\\langle \\mathcal{I}, \\sqsubseteq, \\sqcup, \\sqcap \\rangle$", fontsize=10.5, pad=10, color="#1A365D", fontweight="bold")
    ax1.set_xlim(0, 10)
    ax1.set_ylim(0, 10)
    ax1.axis("off")

    lat_top = dict(boxstyle="round,pad=0.5", fc="#ED8936", ec="#C05621", lw=1.5)
    lat_mid = dict(boxstyle="round,pad=0.4", fc="#E2E8F0", ec="#4A5568", lw=1.2)
    lat_bot = dict(boxstyle="round,pad=0.5", fc="#4299E1", ec="#2B6CB0", lw=1.5)

    ax1.text(5, 8.8, "$\\top = [-\\infty, +\\infty]$\n(Undefined / Over-approximated State)", ha="center", va="center", bbox=lat_top, fontsize=9, color="white", fontweight="bold")
    ax1.text(2.5, 6.0, "$[0, 50]$\n(Reachable Quest Bounds)", ha="center", va="center", bbox=lat_mid, fontsize=8.5)
    ax1.text(7.5, 6.0, "$[10, 20]$\n(Path $\\pi_2$ Bounds)", ha="center", va="center", bbox=lat_mid, fontsize=8.5)
    ax1.text(2.5, 3.5, "$[0, 0]$\n(Initial Value $q_0$)", ha="center", va="center", bbox=lat_mid, fontsize=8.5)
    ax1.text(7.5, 3.5, "$[15, 15]$\n(Singleton State)", ha="center", va="center", bbox=lat_mid, fontsize=8.5)
    ax1.text(5, 1.2, "$\\bot = \\emptyset$\n(Unreachable / Infeasible Path)", ha="center", va="center", bbox=lat_bot, fontsize=9, color="white", fontweight="bold")

    edge_kw = dict(arrowstyle="-", lw=1.2, color="#718096")
    ax1.annotate("", xy=(3.2, 6.7), xytext=(4.3, 8.1), arrowprops=edge_kw)
    ax1.annotate("", xy=(6.8, 6.7), xytext=(5.7, 8.1), arrowprops=edge_kw)
    ax1.annotate("", xy=(2.5, 4.2), xytext=(2.5, 5.3), arrowprops=edge_kw)
    ax1.annotate("", xy=(7.5, 4.2), xytext=(7.5, 5.3), arrowprops=edge_kw)
    ax1.annotate("", xy=(4.3, 1.9), xytext=(3.0, 2.9), arrowprops=edge_kw)
    ax1.annotate("", xy=(5.7, 1.9), xytext=(7.0, 2.9), arrowprops=edge_kw)

    ax1.text(5, 5.0, "Join $\\sqcup$ : $[a, b] \\sqcup [c, d] = [\\min(a, c), \\max(b, d)]$\nMeet $\\sqcap$ : $[a, b] \\sqcap [c, d] = [\\max(a, c), \\min(b, d)]$", ha="center", va="center", fontsize=8, bbox=dict(boxstyle="square,pad=0.3", fc="#F7FAFC", ec="#CBD5E0"))

    # Right: (b) Transfer Function & Guard Evaluation
    ax2.set_title("(b) Transfer Function Across Narrative Decision Choice", fontsize=10.5, pad=10, color="#1A365D", fontweight="bold")
    ax2.set_xlim(0, 10)
    ax2.set_ylim(0, 10)
    ax2.axis("off")

    choice_box = dict(boxstyle="round,pad=0.4", fc="#CBD5E0", ec="#2D3748", lw=1.5)
    branch_a = dict(boxstyle="round,pad=0.4", fc="#EBF8FF", ec="#3182CE", lw=1.2)
    branch_b = dict(boxstyle="round,pad=0.4", fc="#FEFCBF", ec="#D69E2E", lw=1.2)
    join_box = dict(boxstyle="round,pad=0.4", fc="#E6FFFA", ec="#319795", lw=1.5)

    ax2.text(5, 8.8, "Choice Menu: 'How to enter dungeon?'\n$\\mathcal{I}_{in}(v) = [0, 0]$", ha="center", va="center", bbox=choice_box, fontsize=9)
    ax2.text(2.5, 5.8, "Branch 1: 'Charge Front Gate'\n$\\mathcal{U}_1: v \\leftarrow v + 10$\n$\\mathcal{I}_1(v) = [10, 10]$", ha="center", va="center", bbox=branch_a, fontsize=8.5)
    ax2.text(7.5, 5.8, "Branch 2: 'Sneak Through Sewer'\n$\\mathcal{U}_2: v \\leftarrow v + 0$\n$\\mathcal{I}_2(v) = [0, 0]$", ha="center", va="center", bbox=branch_b, fontsize=8.5)
    
    ax2.text(5, 2.8, "Convergence Node (Label $L_c$)\n$\\mathcal{I}_{out}(v) = \\mathcal{I}_1 \\sqcup \\mathcal{I}_2 = [0, 10]$", ha="center", va="center", bbox=join_box, fontsize=9, fontweight="bold")

    arrow_b = dict(arrowstyle="->", lw=1.5, color="#2B6CB0")
    ax2.annotate("", xy=(3.0, 6.7), xytext=(4.3, 8.1), arrowprops=arrow_b)
    ax2.annotate("", xy=(7.0, 6.7), xytext=(5.7, 8.1), arrowprops=arrow_b)
    ax2.annotate("", xy=(4.5, 3.6), xytext=(3.0, 4.9), arrowprops=arrow_b)
    ax2.annotate("", xy=(5.5, 3.6), xytext=(7.0, 4.9), arrowprops=arrow_b)

    ax2.text(5, 0.9, "Guard Evaluation: guard($v \\geq 25$)\n$\\lambda_{\\max}(v) = 10 < 25 \\Rightarrow$ Infeasible Path Anomaly Detected!", ha="center", va="center", fontsize=8.5, color="#9B2C2C", fontweight="bold", bbox=dict(boxstyle="round,pad=0.3", fc="#FFF5F5", ec="#E53E3E"))

    plt.tight_layout()
    out_file = os.path.join(OUTPUT_DIR, "fig2_abstract_interpretation_lattice.png")
    plt.savefig(out_file, dpi=300)
    plt.close()
    print(f"[OK] Rendered Figure 2: {out_file}")

# ==============================================================================
# FIGURE 3: METRIC DISTRIBUTIONS ACROSS 28 BENCHMARK PROJECTS
# ==============================================================================
def plot_fig3(data):
    rows = data["corpus_28"]
    sstats = data["semantic_stats"]
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11.2, 4.5), dpi=300)
    fig.suptitle("Empirical Distribution of Semantic Anomalies across Production Visual Novels", fontsize=12.5, fontweight="bold", y=0.98)

    # Left: (a) Real semantic metric breakdown across affected projects + clean baselines
    targets = ["Echoes (Pre-Fix)", "DDLC", "ToEataGod", "Onigashima", "Nightbound", "TheFifthChoice", "Echoes (Post-Fix)"]
    def find_row(lbl):
        key_map = {"Echoes (Pre-Fix)": "Pre-Fix", "Echoes (Post-Fix)": "Post-Fix"}
        q = key_map.get(lbl, lbl)
        return next(r for r in rows if q in r["name"])

    sel = [find_row(t) for t in targets]
    frr_vals = [r["frr"] for r in sel]
    dsvr_vals = [r["dsvr"] for r in sel]
    igd_vals = [r["igd"] for r in sel]

    x = np.arange(len(targets))
    width = 0.26
    rects1 = ax1.bar(x - width, frr_vals, width, label="False Reachability Rate (FRR)", color="#E53E3E", edgecolor="#9B2C2C")
    rects2 = ax1.bar(x, dsvr_vals, width, label="Dead State Var Ratio (DSVR)", color="#DD6B20", edgecolor="#9C4221")
    rects3 = ax1.bar(x + width, igd_vals, width, label="Infeasible Guard Density (IGD)", color="#3182CE", edgecolor="#2B6CB0")

    ax1.set_ylabel("Metric Value (%)", fontweight="bold")
    ax1.set_title("(a) Semantic Anomalies Across Affected Corpus Projects", fontsize=10, pad=10, fontweight="bold", color="#1A365D")
    ax1.set_xticks(x)
    ax1.set_xticklabels(targets, rotation=20, ha="right", fontsize=8)
    ax1.legend(loc="upper right", framealpha=0.92, fontsize=8)
    ax1.set_ylim(0, 118)
    ax1.grid(axis="y", linestyle="--", alpha=0.5)

    for rects in (rects1, rects2, rects3):
        for rect in rects:
            h = rect.get_height()
            if h >= 1.0:
                ax1.text(rect.get_x() + rect.get_width()/2., h + 1.5, f"{h:.1f}%", ha="center", va="bottom", fontsize=6.8, fontweight="bold")

    # Right: (b) Real Corpus Scatter: Variables vs Reachable Conditional Guards
    vars_all = [r["total_vars"] for r in rows]
    guards_all = [r["reachable_guards"] for r in rows]
    has_anom = [(r["infeasible_guards"] + r["dead_var_checks"]) > 0 for r in rows]

    vx_clean = [v for v, f in zip(vars_all, has_anom) if not f]
    gy_clean = [g for g, f in zip(guards_all, has_anom) if not f]
    vx_anom = [v for v, f in zip(vars_all, has_anom) if f]
    gy_anom = [g for g, f in zip(guards_all, has_anom) if f]

    ax2.scatter(vx_clean, gy_clean, color="#3182CE", s=55, alpha=0.75, edgecolors="#1A365D", label="Semantically Clean (n=22)")
    ax2.scatter(vx_anom, gy_anom, color="#E53E3E", s=110, marker="^", edgecolors="#742A2A", lw=1.4, label="Semantic Anomalies Found (n=6)")

    oni = find_row("Onigashima")
    mtg = find_row("mind the gap")
    ddlc = find_row("DDLC")
    ax2.annotate(f"Onigashima\n({oni['total_vars']} vars, 28 dead)", xy=(oni["total_vars"], oni["reachable_guards"]),
                 xytext=(15, 23),
                 arrowprops=dict(arrowstyle="->", lw=1.1, color="#742A2A"), fontsize=7.6, fontweight="bold", color="#742A2A")
    ax2.annotate(f"mind the gap ({mtg['reachable_guards']} guards)", xy=(mtg["total_vars"], mtg["reachable_guards"]),
                 xytext=(70, 29.5),
                 arrowprops=dict(arrowstyle="->", lw=1.1, color="#1A365D"), fontsize=7.6, color="#1A365D")
    ax2.annotate("DDLC (3 IG, 2 DV)", xy=(ddlc["total_vars"], ddlc["reachable_guards"]),
                 xytext=(ddlc["total_vars"]+55, ddlc["reachable_guards"]+6),
                 arrowprops=dict(arrowstyle="->", lw=1.1, color="#742A2A"), fontsize=7.8, fontweight="bold", color="#742A2A")

    ax2.set_xlabel("Declared State Variables ($|\\mathcal{V}|$)", fontweight="bold")
    ax2.set_ylabel("Reachable Conditional Guards", fontweight="bold")
    ax2.set_title("(b) State Variables vs. Reachable Guards ($N=28$)", fontsize=10, pad=10, fontweight="bold", color="#1A365D")
    ax2.grid(True, linestyle="--", alpha=0.5)
    ax2.legend(loc="upper right", framealpha=0.92, fontsize=8)
    ax2.text(0.55, 0.56,
             f"Spearman Vars vs Anom:\n  rho={sstats['spearman_vars_vs_anom']['rho']:.3f}, p={sstats['spearman_vars_vs_anom']['p']:.4f}\n"
             f"Corpus Affected: 21.4%\n  (95% CI [10.2%, 39.5%])",
             transform=ax2.transAxes, fontsize=7.6,
             bbox=dict(boxstyle="round,pad=0.35", facecolor="#F7FAFC", edgecolor="#CBD5E0"))

    plt.tight_layout()
    out_file = os.path.join(OUTPUT_DIR, "fig3_frr_dsvr_distribution.png")
    plt.savefig(out_file, dpi=300)
    plt.close()
    print(f"[OK] Rendered Figure 3: {out_file}")

def plot_fig4(data):
    rows = data["corpus_28"]
    sstats = data["semantic_stats"]
    gt40 = data["paper2_gt40_semantic"]
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11.2, 4.5), dpi=300)
    fig.suptitle("Semantic Verification Scalability and Ground-Truth Baseline Comparison", fontsize=12.5, fontweight="bold", y=0.98)

    # Left: (a) Real OLS Scaling of StateEvaluator execution latency vs graph size
    elems = np.array([r["nodes"] + r["edges"] for r in rows], dtype=float)
    sem_ms = np.array([r["sem_ms"] for r in rows], dtype=float)
    ols = stats.linregress(elems, sem_ms)

    ax1.scatter(elems, sem_ms, color="#2B6CB0", s=50, alpha=0.82, edgecolors="white", label="Measured Evaluator Latency")
    xs = np.linspace(0, max(elems) * 1.03, 100)
    ax1.plot(xs, ols.intercept + ols.slope * xs, "--", color="#E53E3E", lw=1.6,
             label=f"OLS Linear Fit ($R^2={sstats['ols_latency']['r2']:.4f}$)")

    ax1.annotate(f"Ebon Light (5,228 elem)\n{sstats['totals']['max_sem_ms']:.2f} ms", xy=(5228, sstats['totals']['max_sem_ms']),
                 xytext=(2900, 2.85), arrowprops=dict(arrowstyle="->", lw=1.2, color="#1A365D"), fontsize=8, fontweight="bold")
    ax1.set_xlabel("Graph Size ($|V| + |E|$)", fontweight="bold")
    ax1.set_ylabel("State Evaluator Runtime (ms)", fontweight="bold")
    ax1.set_title("(a) Sub-4ms Linear Latency Scaling ($N=28$)", fontsize=10, pad=10, fontweight="bold", color="#1A365D")
    ax1.grid(True, linestyle="--", alpha=0.5)
    ax1.legend(loc="upper left", fontsize=8)
    ax1.text(0.45, 0.10,
             f"Slope = {ols.slope:.5f} ms/elem\n"
             f"Mean = {sstats['totals']['mean_sem_ms']:.2f} ms\n"
             f"Max = {sstats['totals']['max_sem_ms']:.2f} ms\n"
             f"p = {ols.pvalue:.2e}",
             transform=ax1.transAxes, fontsize=7.8,
             bbox=dict(boxstyle="round,pad=0.35", facecolor="#F7FAFC", edgecolor="#CBD5E0"))

    # Right: (b) Controlled 40-Case Semantic Ground Truth vs Baselines B1 & B2
    bmodels = ["B1: Pure\nTopological", "B2: Stateful\nExplore (K=200)", "Proposed\nInterval GNSA"]
    bkeys = ["B1_Topological", "B2_StatefulExplore200", "Proposed_Interval"]
    prec_v = [gt40[k]["precision"] for k in bkeys]
    rec_v = [gt40[k]["recall"] for k in bkeys]
    f1_v = [gt40[k]["f1"] for k in bkeys]
    acc_v = [gt40[k]["accuracy_pct"] for k in bkeys]

    x = np.arange(len(bmodels))
    w = 0.2
    b_p = ax2.bar(x - 1.5*w, prec_v, width=w, label="Precision (%)", color="#718096")
    b_r = ax2.bar(x - 0.5*w, rec_v, width=w, label="Recall (%)", color="#2F855A")
    b_f = ax2.bar(x + 0.5*w, f1_v, width=w, label="F1-Score (%)", color="#3182CE")
    b_a = ax2.bar(x + 1.5*w, acc_v, width=w, label="Accuracy (%)", color="#DD6B20")
    for bars in (b_p, b_r, b_f, b_a):
        for bar in bars:
            h = bar.get_height()
            ax2.text(bar.get_x() + bar.get_width()/2., h + 1.5, f"{h:.0f}", ha="center", va="bottom", fontsize=7.0, fontweight="bold")

    ax2.set_xticks(x)
    ax2.set_xticklabels(bmodels, fontsize=8.5)
    ax2.set_ylim(0, 134)
    ax2.set_ylabel("Classification Score (%)", fontweight="bold")
    ax2.set_title("(b) Controlled GT-40 Semantic Ground-Truth Comparison", fontsize=10, pad=10, fontweight="bold", color="#1A365D")
    ax2.grid(axis="y", linestyle="--", alpha=0.5)
    ax2.legend(loc="upper left", ncol=2, fontsize=7.5, framealpha=0.94)
    ax2.text(0.115, 0.36,
             f"B2: 10 FPs on feasible 6-step paths\n"
             f"McNemar vs B1: p=1.86e-9\nMcNemar vs B2: p=0.00195",
             transform=ax2.transAxes, fontsize=7.1,
             bbox=dict(boxstyle="round,pad=0.3", facecolor="#FFF8E1", edgecolor="#FFB300"))

    plt.tight_layout()
    out_file = os.path.join(OUTPUT_DIR, "fig4_computation_time_scaling.png")
    plt.savefig(out_file, dpi=300)
    plt.close()
    print(f"[OK] Rendered Figure 4: {out_file}")


def write_tab_28(data):
    rows = data["corpus_28"]
    st = data["semantic_stats"]["totals"]
    def esc(s):
        return (s.replace("_", "\\_").replace("&", "\\&").replace("%", "\\%")
                .replace(" (Pre-Fix / Buggy)", " (Pre-Fix)")
                .replace(" (Post-Fix / Corrected)", " (Post-Fix)")
                .replace(" (Ren'Py Canonical Sample)", " (Canonical)")
                .replace("Goro Akechi Dating Simulator", "Goro Akechi Sim")
                .replace("Beyond the Turquoise Stars", "Turquoise Stars")
                .replace("doki-doki-spooky-spaghetti", "Spooky Spaghetti")
                .replace("ebon\\_light\\_baseline", "Ebon Light"))
    out_path = os.path.join(os.path.dirname(__file__), "tab_benchmark_28.tex")
    lines = [
        "% Auto-generated from verified StateEvaluator execution (paper2_results.json)",
        "\\begin{table*}[t]",
        "\\centering",
        "\\small",
        "\\caption{Corpus-wide Empirical Evaluation of State-Aware Semantic Verification across 28 Visual Novel Projects ($N=6,701$ AST nodes, $6,547$ edges).}",
        "\\label{tab:corpus_28_benchmark}",
        "\\resizebox{\\textwidth}{!}{%",
        "\\begin{tabular}{@{}rlcrrrrrrrrrrr@{}}",
        "\\toprule",
        "\\textbf{\\#} & \\textbf{Project Title} & \\textbf{Tier} & \\textbf{$|V|$} & \\textbf{$|E|$} & \\textbf{Top. End} & \\textbf{Sem. End} & \\textbf{FRR (\\%)} & \\textbf{Vars} & \\textbf{DV} & \\textbf{DSVR (\\%)} & \\textbf{Guards} & \\textbf{IG / IGD (\\%)} & \\textbf{Time (ms)} \\\\",
        "\\midrule",
    ]
    for r in rows:
        nm = esc(r["name"])
        hi = (r["infeasible_guards"] + r["dead_var_checks"]) > 0
        frr_s = f"\\textbf{{{r['frr']:.2f}}}" if r["frr"] > 0 else f"{r['frr']:.2f}"
        dsvr_s = f"\\textbf{{{r['dsvr']:.2f}}}" if r["dsvr"] > 0 else f"{r['dsvr']:.2f}"
        ig_s = f"\\textbf{{{r['infeasible_guards']} / {r['igd']:.2f}}}" if r["infeasible_guards"] > 0 else f"0 / 0.00"
        nm_s = f"\\textbf{{{nm}}}" if hi else nm
        lines.append(
            f"{r['id']} & {nm_s} & {r['tier']} & {r['nodes']} & {r['edges']} & {r['topol_endings']} & "
            f"{r['sem_endings']} & {frr_s} & {r['total_vars']} & {r['distinct_dead_vars']} & {dsvr_s} & "
            f"{r['reachable_guards']} & {ig_s} & {r['sem_ms']:.2f} \\\\"
        )
    lines.extend([
        "\\midrule",
        f"\\multicolumn{{3}}{{@{{}}l}}{{\\textbf{{Corpus Aggregates / Means}}}} & \\textbf{{{st['nodes']:,}}} & \\textbf{{{st['edges']:,}}} & "
        f"\\textbf{{{st['topol_endings']}}} & \\textbf{{{st['sem_endings']}}} & \\textbf{{{st['mean_frr_pct']:.2f}}} & "
        f"\\textbf{{{st['total_vars']:,}}} & \\textbf{{{st['distinct_dead_vars']}}} & \\textbf{{{st['mean_dsvr_pct']:.2f}}} & "
        f"\\textbf{{{st['reachable_guards']}}} & \\textbf{{{st['infeasible_guards']} / {st['mean_igd_pct']:.2f}}} & \\textbf{{{st['mean_sem_ms']:.2f}}} \\\\",
        "\\bottomrule",
        "\\end{tabular}%",
        "}",
        "\\vspace{1mm}",
        "\\flushleft{\\footnotesize \\textit{Note:} Top. End / Sem. End = Topologically vs. Semantically reachable endings; FRR = False Reachability Rate; Vars = declared state variables; DV = distinct dead state variables (spanning 38 total dead-variable check occurrences); DSVR = Dead State Variable Ratio; Guards = reachable conditional transitions; IG / IGD = Infeasible Guards / Infeasible Guard Density. Runtime reflects pure \\texttt{StateEvaluator} latency in milliseconds (mean = 0.27 ms, max = 3.53 ms).}",
        "\\end{table*}",
    ])
    with open(out_path, "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")
    print(f"[OK] Wrote {out_path}")


if __name__ == "__main__":
    res_file = os.path.join(os.path.dirname(__file__), "paper2_results.json")
    data = json.load(open(res_file, encoding="utf-8"))
    plot_fig1()
    plot_fig2()
    plot_fig3(data)
    plot_fig4(data)
    write_tab_28(data)
    print("\nAll 4 Paper 2 figures and tab_benchmark_28.tex generated cleanly!")

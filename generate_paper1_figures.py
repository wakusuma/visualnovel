#!/usr/bin/env python3
"""
Generate all publication figures and the reconciled 28-project LaTeX table
for Paper 1 from verified JSON metrics (paper1_results.json).
"""
import json
import os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
from matplotlib.patches import FancyBboxPatch
import numpy as np
from scipy import stats

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
FIGS_DIR = os.path.join(SCRIPT_DIR, "figs_p1")
os.makedirs(FIGS_DIR, exist_ok=True)
RES_PATH = os.path.join(SCRIPT_DIR, "paper1_results.json")

plt.rcParams.update({
    "font.family": "DejaVu Sans",
    "font.size": 9.5,
    "axes.titlesize": 10.5,
    "axes.titleweight": "bold",
    "axes.labelsize": 9.5,
    "xtick.labelsize": 8.5,
    "ytick.labelsize": 8.5,
    "legend.fontsize": 8.5,
    "figure.facecolor": "white",
    "axes.facecolor": "white",
})


def make_fig1_architecture():
    fig, ax = plt.subplots(figsize=(11.2, 4.4))
    ax.set_xlim(0, 11.2)
    ax.set_ylim(0, 4.4)
    ax.axis("off")

    boxes = [
        (0.25, 1.55, 2.1, 1.85, "#E8F1FA", "#1F4E79", "1. DSL Ingestion\n& AST Extraction",
         "Raw .rpy / .rpyc\nRules R1-R6:\nLabel, Jump, Call,\nMenu, If/Else, Return"),
        (2.85, 1.55, 2.25, 1.85, "#E9F5EC", "#2E7D32", "2. Directed CFG\nConstruction",
         "G = <V, E, v0, T>\nMenu Choices E_choice\nConditional E_cond\nBroken Refs E_broken"),
        (5.60, 1.55, 2.35, 1.85, "#FFF4E5", "#B25E09", "3. Exhaustive BFS\n& DFS Reachability",
         "Algorithm 1 O(|V|+|E|)\nReachable Closure V_R\nEnding Closure T_R\nDead-End/Orphan Scan"),
        (8.45, 1.55, 2.45, 1.85, "#F3E8FD", "#5E35B1", "4. ISO/IEC 25010\nQuality Audit",
         "NRR, ECR, CSI, McCabe\nDefects: BJ, DE, Orphan\nCompleteness & Grade\nWeb + CLI Replication"),
    ]
    for x, y, w, h, fc, ec, title, body in boxes:
        patch = FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.08,rounding_size=0.14",
                               facecolor=fc, edgecolor=ec, linewidth=1.8)
        ax.add_patch(patch)
        ax.text(x + w / 2, y + h - 0.34, title, ha="center", va="center",
                fontsize=9.5, fontweight="bold", color=ec)
        ax.plot([x + 0.12, x + w - 0.12], [y + h - 0.68, y + h - 0.68], color=ec, lw=0.8, alpha=0.5)
        ax.text(x + w / 2, y + 0.56, body, ha="center", va="center",
                fontsize=8.2, color="#222222", linespacing=1.35)

    arrows = [(2.44, 2.48, 2.77, 2.48), (5.19, 2.48, 5.52, 2.48), (8.04, 2.48, 8.37, 2.48)]
    for x0, y0, x1, y1 in arrows:
        ax.annotate("", xy=(x1, y1), xytext=(x0, y0),
                    arrowprops=dict(arrowstyle="-|>", color="#333333", lw=2.0, mutation_scale=15))

    # Bottom validation & baseline comparison banner
    bot = FancyBboxPatch((0.25, 0.25), 10.65, 0.92, boxstyle="round,pad=0.06,rounding_size=0.12",
                         facecolor="#F8F9FA", edgecolor="#546E7A", linewidth=1.2, linestyle="--")
    ax.add_patch(bot)
    ax.text(5.575, 0.71,
            "Empirical Evaluation & Baselines: GT-40 Ground Truth Suite + 28 Production Visual Novels (6,701 Nodes, 6,547 Edges)\n"
            "Paired Baselines: B1 (Syntactic Lint) | B2 (K=100 Random-Walk Playtester) | External Puchalski (2026) Twee Benchmark",
            ha="center", va="center", fontsize=8.5, color="#263238", linespacing=1.45)

    ax.annotate("", xy=(9.675, 1.48), xytext=(9.675, 1.22),
                arrowprops=dict(arrowstyle="<->", color="#546E7A", lw=1.3))

    plt.tight_layout(pad=0.3)
    plt.savefig(os.path.join(FIGS_DIR, "fig1_architecture.png"), dpi=300)
    plt.close(fig)


def make_fig2_corpus_tiers(data):
    rows = data["corpus_28"]
    cstats = data["corpus_stats"]
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11.0, 4.3))

    tiers = ["Small", "Medium", "Large"]
    nrr_groups = [[r["nrr"] for r in rows if r["tier"] == t] for t in tiers]
    ecr_groups = [[r["ecr"] for r in rows if r["tier"] == t] for t in tiers]
    pos_nrr = [1.0, 2.4, 3.8]
    pos_ecr = [1.55, 2.95, 4.35]

    bp1 = ax1.boxplot(nrr_groups, positions=pos_nrr, widths=0.45, patch_artist=True,
                      boxprops=dict(facecolor="#4C78A8", alpha=0.82),
                      medianprops=dict(color="#111111", linewidth=1.8))
    bp2 = ax1.boxplot(ecr_groups, positions=pos_ecr, widths=0.45, patch_artist=True,
                      boxprops=dict(facecolor="#F58518", alpha=0.82),
                      medianprops=dict(color="#111111", linewidth=1.8))

    ax1.set_xticks([1.275, 2.675, 4.075])
    ax1.set_xticklabels([f"Small\n(n={cstats['tiers']['Small']['n']})",
                         f"Medium\n(n={cstats['tiers']['Medium']['n']})",
                         f"Large\n(n={cstats['tiers']['Large']['n']})"])
    ax1.set_ylabel("Coverage Rate (%)")
    ax1.set_ylim(-5, 115)
    ax1.grid(axis="y", linestyle=":", alpha=0.5)
    ax1.set_title("(a) Reachability & Ending Coverage by Script Tier")
    ax1.legend([bp1["boxes"][0], bp2["boxes"][0]], ["NRR (%)", "ECR (%)"], loc="upper right", frameon=True)
    ax1.text(0.55, 0.56,
             f"Kruskal-Wallis NRR:\n  H={cstats['kruskal_nrr']['H']:.2f}, p={cstats['kruskal_nrr']['p']:.4f}\n"
             f"Small vs Large:\n  delta={cstats['mw_small_large_nrr']['cliffs_delta']:.2f}, p={cstats['mw_small_large_nrr']['p']:.4f}\n"
             f"Spearman Nodes-NRR:\n  rho={cstats['spearman_nodes_nrr']['rho']:.3f}",
             transform=ax1.transAxes, fontsize=7.6,
             bbox=dict(boxstyle="round,pad=0.35", facecolor="#F4F6F8", edgecolor="#B0BEC5"))

    # Panel (b) OLS latency vs graph size |V| + |E|
    elems = np.array([r["nodes"] + r["edges"] for r in rows], dtype=float)
    ms = np.array([r["topol_ms"] for r in rows], dtype=float)
    tier_colors = {"Small": "#2E7D32", "Medium": "#1565C0", "Large": "#C62828"}
    for t in tiers:
        mask = [r["tier"] == t for r in rows]
        ax2.scatter(elems[mask], ms[mask], label=f"{t} Projects", color=tier_colors[t], s=48, alpha=0.85, edgecolors="white")
    ols = stats.linregress(elems, ms)
    xs = np.linspace(0, max(elems) * 1.03, 100)
    ax2.plot(xs, ols.intercept + ols.slope * xs, color="#222222", linestyle="--", linewidth=1.6,
             label=f"OLS Fit (R2={cstats['ols_runtime']['r2']:.3f})")
    ax2.set_xlabel("Control-Flow Graph Size (|V| + |E|)")
    ax2.set_ylabel("Verification Runtime (ms)")
    ax2.set_title("(b) Runtime Scalability vs. Graph Size (OLS Fit)")
    ax2.grid(True, linestyle=":", alpha=0.5)
    ax2.legend(loc="upper left", frameon=True)
    ax2.text(0.42, 0.08,
             f"Slope = {ols.slope:.4f} ms/elem\n"
             f"Mean = {cstats['totals']['mean_ms']:.2f} ms\n"
             f"Max = {cstats['totals']['max_ms']:.2f} ms",
             transform=ax2.transAxes, fontsize=8.0,
             bbox=dict(boxstyle="round,pad=0.35", facecolor="#F4F6F8", edgecolor="#B0BEC5"))

    plt.tight_layout(pad=0.9)
    plt.savefig(os.path.join(FIGS_DIR, "fig2_corpus_tiers.png"), dpi=300)
    plt.close(fig)


def make_fig3_baseline_comparison(data):
    gt = data["paper1_gt40"]
    tot = data["corpus_stats"]["totals"]
    cstats = data["corpus_stats"]

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11.0, 4.3))

    models = ["B1: Syntactic\nLint", "B2: Explore\n(K=100)", "Proposed\nGraph"]
    keys = ["B1_Lint", "B2_Explore100", "Proposed_Graph"]
    recalls = [gt[k]["recall"] for k in keys]
    f1s = [gt[k]["f1"] for k in keys]
    accs = [gt[k]["accuracy_pct"] for k in keys]

    x = np.arange(len(models))
    w = 0.25
    b1 = ax1.bar(x - w, recalls, width=w, label="Recall (%)", color="#54A24B")
    b2 = ax1.bar(x, f1s, width=w, label="F1-Score (%)", color="#4C78A8")
    b3 = ax1.bar(x + w, accs, width=w, label="Accuracy (%)", color="#F58518")
    for bars in [b1, b2, b3]:
        for bar in bars:
            h = bar.get_height()
            ax1.text(bar.get_x() + bar.get_width() / 2, h + 1.5, f"{h:.1f}", ha="center", va="bottom", fontsize=7.5)

    ax1.set_xticks(x)
    ax1.set_xticklabels(models)
    ax1.set_ylim(0, 116)
    ax1.set_ylabel("Percentage (%)")
    ax1.set_title("(a) Controlled GT-40 Detection vs. Baselines")
    ax1.grid(axis="y", linestyle=":", alpha=0.5)
    ax1.legend(loc="upper left", frameon=True)
    ax1.text(0.03, 0.68,
             f"McNemar vs B1: p=1.91e-6\nMcNemar vs B2: p=0.00195",
             transform=ax1.transAxes, fontsize=7.8,
             bbox=dict(boxstyle="round,pad=0.3", facecolor="#FFF8E1", edgecolor="#FFB300"))

    # Panel (b) Paired 28-Project Corpus: Defects detected & Mean ECR
    ax2_r = ax2.twinx()
    methods = ["B1: Lint", "B2: Random\nWalk (K=100)", "Proposed\nGraph"]
    def_counts = [tot["b1_defects"], tot["b2_defects"], tot["proposed_defects"]]
    ecr_means = [0.0, tot["b2_mean_ecr"], tot["mean_ecr"]]  # B1 computes no ECR

    x2 = np.arange(len(methods))
    bars_def = ax2.bar(x2 - 0.17, def_counts, width=0.33, color="#4C78A8", label="Structural Defects Detected")
    bars_ecr = ax2_r.bar(x2 + 0.17, ecr_means, width=0.33, color="#E45756", alpha=0.85, label="Mean Ending Coverage (%)")
    for bar, v in zip(bars_def, def_counts):
        ax2.text(bar.get_x() + bar.get_width()/2, v + 5, f"{v}", ha="center", va="bottom", fontsize=8.2, fontweight="bold")
    for idx_b, (bar, v) in enumerate(zip(bars_ecr, ecr_means)):
        lbl = "N/A" if idx_b == 0 else f"{v:.1f}%"
        ax2_r.text(bar.get_x() + bar.get_width()/2, v + 1.2, lbl, ha="center", va="bottom", fontsize=8.0, color="#B71C1C")

    ax2.set_xticks(x2)
    ax2.set_xticklabels(methods)
    ax2.set_ylim(0, 305)
    ax2_r.set_ylim(0, 56)
    ax2.set_ylabel("Defects Detected (28 Projects)", color="#1F4E79")
    ax2_r.set_ylabel("Mean Ending Coverage ECR (%)", color="#B71C1C")
    ax2.set_title("(b) Paired 28-Project Corpus Baseline Gains")
    ax2.grid(axis="y", linestyle=":", alpha=0.5)

    lines1, labels1 = ax2.get_legend_handles_labels()
    lines2, labels2 = ax2_r.get_legend_handles_labels()
    ax2.legend(lines1 + lines2, labels1 + labels2, loc="upper left", frameon=True, fontsize=7.8)
    ax2.text(0.03, 0.66,
             f"Wilcoxon Defects vs B1: p={cstats['wilcoxon_def_vs_b1']['p']:.5f}\n"
             f"Wilcoxon Defects vs B2: p={cstats['wilcoxon_def_vs_b2']['p']:.5f}\n"
             f"Wilcoxon ECR vs B2: p={cstats['wilcoxon_ecr_vs_b2']['p']:.4f}",
             transform=ax2.transAxes, fontsize=7.6,
             bbox=dict(boxstyle="round,pad=0.3", facecolor="#F4F6F8", edgecolor="#B0BEC5"))

    plt.tight_layout(pad=0.9)
    plt.savefig(os.path.join(FIGS_DIR, "fig3_baseline_comparison.png"), dpi=300)
    plt.close(fig)


def make_fig4_quality_puchalski(data):
    cstats = data["corpus_stats"]
    puch = data["external_puchalski_2026"]

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11.0, 4.2))

    # Panel (a) Corpus prevalence + 95% Wilson CIs
    cis = cstats["wilson_cis"]
    cats = ["Grade C\n(Critical)", "Dead Code\n(NRR<100%)", "Structural\nRepairable", "Grade A\n(Ideal)"]
    ckeys = ["grade_c", "deadcode", "repairable", "grade_a"]
    pcts = [cis[k]["pct"] for k in ckeys]
    err_low = [cis[k]["pct"] - cis[k]["ci95"][0] for k in ckeys]
    err_high = [cis[k]["ci95"][1] - cis[k]["pct"] for k in ckeys]
    colors = ["#E45756", "#F58518", "#4C78A8", "#54A24B"]

    bars = ax1.bar(cats, pcts, yerr=[err_low, err_high], capsize=5, color=colors, alpha=0.88, ecolor="#333333")
    for bar, k in zip(bars, ckeys):
        h = bar.get_height()
        ax1.text(bar.get_x() + bar.get_width()/2, h + (cis[k]["ci95"][1] - h) + 2.5,
                 f"{h:.1f}%\n({cis[k]['k']}/28)", ha="center", va="bottom", fontsize=7.8)
    ax1.set_ylim(0, 112)
    ax1.set_ylabel("Corpus Share (%) with 95% Wilson CI")
    ax1.set_title("(a) ISO/IEC 25010 Health & Anomaly Prevalence")
    ax1.grid(axis="y", linestyle=":", alpha=0.5)

    # Panel (b) External Benchmark: Puchalski (2026) Twee logs vs Deterministic Graph Pass
    runs = puch.get("runs", [])
    labels_p = [r["file"].replace(".csv", "").replace("log_", "") for r in runs]
    rounds = [r["rounds"] for r in runs]
    init_defs = [r["init_undefined"] + r["init_dead"] + r["init_asymmetries"] for r in runs]
    conv_cols = ["#4C78A8" if r["converged_zero_defects"] else "#E45756" for r in runs]

    x_p = np.arange(len(runs))
    b_r = ax2.bar(x_p - 0.18, rounds, width=0.35, color=conv_cols, label="LLM Repair Rounds Needed")
    b_d = ax2.bar(x_p + 0.18, init_defs, width=0.35, color="#F58518", alpha=0.85, label="Initial Graph Defects")
    for bar, v in zip(b_r, rounds):
        ax2.text(bar.get_x() + bar.get_width()/2, v + 2.5, str(v), ha="center", va="bottom", fontsize=8.0)
    for bar, v in zip(b_d, init_defs):
        ax2.text(bar.get_x() + bar.get_width()/2, v + 2.5, str(v), ha="center", va="bottom", fontsize=8.0)

    ax2.axhline(1, color="#2E7D32", linestyle="--", linewidth=1.6, label="Proposed Single-Pass Detection (1 pass)")
    ax2.set_xticks(x_p)
    ax2.set_xticklabels(["Default", "Run 19_12", "Medium\n(Failed 0-Def)", "Minimal", "Minimal 2"])
    ax2.set_ylabel("Iteration Rounds / Defect Count")
    ax2.set_ylim(0, 162)
    ax2.set_title("(b) External Puchalski (2026) Twee Iteration Overhead")
    ax2.grid(axis="y", linestyle=":", alpha=0.5)
    ax2.legend(loc="upper right", frameon=True, fontsize=7.6)

    plt.tight_layout(pad=0.9)
    plt.savefig(os.path.join(FIGS_DIR, "fig4_quality_puchalski.png"), dpi=300)
    plt.close(fig)


def tex_escape(s: str) -> str:
    return (s.replace("_", "\\_").replace("&", "\\&").replace("%", "\\%")
            .replace(" (Pre-Fix / Buggy)", " (Pre-Fix)")
            .replace(" (Post-Fix / Corrected)", " (Post-Fix)")
            .replace(" (Ren'Py Canonical Sample)", " (Canonical)")
            .replace("Goro Akechi Dating Simulator", "Goro Akechi Sim")
            .replace("Beyond the Turquoise Stars", "Turquoise Stars")
            .replace("doki-doki-spooky-spaghetti", "Spooky Spaghetti")
            .replace("ebon\\_light\\_baseline", "Ebon Light"))


def write_latex_table(data):
    rows = data["corpus_28"]
    tot = data["corpus_stats"]["totals"]
    out_path = os.path.join(SCRIPT_DIR, "tab_p1_corpus_28.tex")
    lines = [
        "% Auto-generated from verified live engine execution (paper1_results.json)",
        "\\begin{table*}[t]",
        "\\centering",
        "\\caption{Empirical verification across 28 production visual novel scripts ($N = 6,701$ AST nodes, $6,547$ control-flow edges), reconciled with the live verification service.}",
        "\\label{tab:corpus28}",
        "\\scriptsize",
        "\\setlength{\\tabcolsep}{3.8pt}",
        "\\begin{tabular}{@{}cllrrrrrrrrrr@{}}",
        "\\toprule",
        "ID & Project (Short Name) & Tier & Files & $|V|$ & $|E|$ & NRR (\\%) & End (R/T) & ECR (\\%) & BJ & DE & Grade & Time (ms) \\\\",
        "\\midrule",
    ]
    for r in rows:
        nm = tex_escape(r["name"])
        gr = r["health_grade"].replace("Grade ", "")
        end_str = f"{r['topol_endings']}/{r['total_endings']}"
        lines.append(
            f"{r['id']} & {nm} & {r['tier']} & {r['files']} & {r['nodes']} & {r['edges']} & "
            f"{r['nrr']:.2f} & {end_str} & {r['ecr']:.2f} & {r['broken_jumps']} & {r['dead_ends']} & {gr} & {r['topol_ms']:.2f} \\\\"
        )
    lines.extend([
        "\\midrule",
        f"\\multicolumn{{3}}{{@{{}}l}}{{\\textbf{{Corpus Aggregate / Mean}}}} & \\textbf{{{sum(r['files'] for r in rows)}}} & "
        f"\\textbf{{{tot['nodes']:,}}} & \\textbf{{{tot['edges']:,}}} & \\textbf{{{tot['mean_nrr']:.2f}}} & "
        f"\\textbf{{{tot['topol_endings']}/{tot['endings']}}} & \\textbf{{{tot['mean_ecr']:.2f}}} & "
        f"\\textbf{{{tot['broken_jumps']}}} & \\textbf{{{tot['dead_ends']}}} & \\textbf{{5A/23C}} & \\textbf{{{tot['mean_ms']:.2f}}} \\\\",
        "\\bottomrule",
        "\\end{tabular}",
        "\\end{table*}",
    ])
    with open(out_path, "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")
    print("Wrote", out_path)


def main():
    data = json.load(open(RES_PATH, encoding="utf-8"))
    make_fig1_architecture()
    make_fig2_corpus_tiers(data)
    make_fig3_baseline_comparison(data)
    make_fig4_quality_puchalski(data)
    write_latex_table(data)
    print("Generated all 4 figures and tab_p1_corpus_28.tex cleanly!")


if __name__ == "__main__":
    main()

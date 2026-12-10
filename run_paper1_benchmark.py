#!/usr/bin/env python3
"""
Paper 1 Replication & Statistical Evaluation Script
---------------------------------------------------
Reproduces all empirical metrics, baseline comparisons (B1 Syntactic Lint,
B2 Bounded Random-Walk Explorer K=100, and external Puchalski & Wozna-Szczesniak 2026
Twine logs), 40-case controlled ground-truth verification, and non-parametric / OLS
statistical tests reported in Paper 1.

Usage:
  python3 run_paper1_benchmark.py            # Run GT-40 + Stats on verified corpus & samples
  python3 run_paper1_benchmark.py --live     # Re-run live parser/analyzer on /tmp/corpus28_cache if present
"""
import argparse
import glob
import json
import math
import os
import random
import re
import sys
import time
from typing import Any, Dict, List

import numpy as np
from scipy import stats

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
for _cand in [SCRIPT_DIR, os.path.abspath(os.path.join(SCRIPT_DIR, "..")), os.path.abspath(os.path.join(SCRIPT_DIR, "..", ".."))]:
    if os.path.isdir(os.path.join(_cand, "engine")) and _cand not in sys.path:
        sys.path.insert(0, _cand)
REPO_ROOT = os.path.abspath(os.path.join(SCRIPT_DIR, "..", ".."))

from engine.parser import RenPyParser
from engine.graph_builder import GraphBuilder
from engine.analyzer import ReachabilityAnalyzer


def find_sample_script(slug: str) -> str:
    for base in [SCRIPT_DIR, os.path.abspath(os.path.join(SCRIPT_DIR, "..")), REPO_ROOT]:
        for sub in ["samples", "saved_projects"]:
            p = os.path.join(base, sub, slug, "scripts", "script.rpy")
            if os.path.exists(p):
                return p
    raise FileNotFoundError(f"Sample script not found for {slug}")


def find_data_json() -> str:
    for base in [SCRIPT_DIR, os.path.abspath(os.path.join(SCRIPT_DIR, "..")), REPO_ROOT]:
        p = os.path.join(base, "replication_data", "corpus_28_verified.json")
        if os.path.exists(p):
            return p
    return os.path.join(REPO_ROOT, "replication_data", "corpus_28_verified.json")


def wilson_ci(k: int, n: int, z: float = 1.959963984540054) -> List[float]:
    if n == 0:
        return [0.0, 0.0]
    p = k / n
    denom = 1.0 + z * z / n
    center = (p + z * z / (2.0 * n)) / denom
    half = (z * math.sqrt((p * (1.0 - p) + z * z / (4.0 * n)) / n)) / denom
    return [round(max(0.0, center - half) * 100.0, 2), round(min(1.0, center + half) * 100.0, 2)]


def mcnemar_exact(both_right: int, prop_only: int, base_only: int, both_wrong: int) -> Dict[str, Any]:
    n_disc = prop_only + base_only
    if n_disc == 0:
        return {"n_disc": 0, "prop_only": 0, "base_only": 0, "p_value": 1.0}
    res = stats.binomtest(min(prop_only, base_only), n_disc, 0.5, alternative="two-sided")
    return {"n_disc": n_disc, "prop_only": prop_only, "base_only": base_only, "p_value": float(res.pvalue)}


def run_b1_syntactic_lint(scripts: Dict[str, str]) -> Dict[str, Any]:
    t0 = time.perf_counter()
    parser = RenPyParser()
    labels = parser.parse_scripts(scripts)
    known = parser.all_label_names
    broken = set()
    for lname, lbl in labels.items():
        for tgt, _ln, _cd in getattr(lbl, "direct_jumps", []):
            if tgt and tgt not in known:
                broken.add((lname, tgt))
        for tgt, _ln, _cd in getattr(lbl, "direct_calls", []):
            if tgt and tgt not in known:
                broken.add((lname, tgt))
        for m in getattr(lbl, "menus", []):
            for ch in getattr(m, "choices", []):
                if ch.target_jump and ch.target_jump not in known:
                    broken.add((lname, ch.target_jump))
                if ch.target_call and ch.target_call not in known:
                    broken.add((lname, ch.target_call))
        for cond in getattr(lbl, "conditions", []):
            for br in getattr(cond, "branches", []):
                if br.target_jump and br.target_jump not in known:
                    broken.add((lname, br.target_jump))
                if br.target_call and br.target_call not in known:
                    broken.add((lname, br.target_call))
    return {"broken_jumps_detected": len(broken), "time_ms": round((time.perf_counter() - t0) * 1000.0, 3)}


def run_b2_random_walk(graph, start_node: str, k_rollouts: int = 100, max_depth: int = 80, seed: int = 42) -> Dict[str, Any]:
    t0 = time.perf_counter()
    rng = random.Random(seed)
    visited = set()
    endings_hit = set()
    dead_ends_hit = set()
    broken_hit = set()
    endings_all = {n for n, d in graph.nodes(data=True) if d.get("is_ending", False)}
    broken_all = {n for n, d in graph.nodes(data=True) if d.get("node_type") == "broken_jump"}

    if start_node and graph.has_node(start_node):
        for _ in range(k_rollouts):
            curr = start_node
            visited.add(curr)
            for _step in range(max_depth):
                succs = list(graph.successors(curr))
                if not succs:
                    if curr in endings_all:
                        endings_hit.add(curr)
                    elif curr not in broken_all:
                        dead_ends_hit.add(curr)
                    break
                curr = rng.choice(succs)
                visited.add(curr)
                if curr in broken_all:
                    broken_hit.add(curr)
                    break
                if curr in endings_all and graph.out_degree(curr) == 0:
                    endings_hit.add(curr)
                    break

    total_v = len(graph.nodes)
    total_e_end = len(endings_all)
    return {
        "nrr_discovered": round(len(visited) / total_v * 100.0, 2) if total_v else 0.0,
        "ecr_discovered": round(len(endings_hit) / total_e_end * 100.0, 2) if total_e_end else 0.0,
        "defects_discovered": len(broken_hit) + len(dead_ends_hit),
        "hit_broken_set": broken_hit,
        "hit_dead_ends_set": dead_ends_hit,
        "time_ms": round((time.perf_counter() - t0) * 1000.0, 3),
    }


def evaluate_ground_truth_40() -> Dict[str, Any]:
    echoes_path = find_sample_script("echoes_post_fix")
    tq_path = find_sample_script("the_question")
    clean_echoes = open(echoes_path, encoding="utf-8").read()
    clean_tq = open(tq_path, encoding="utf-8").read()

    cases = []
    for k in range(5):
        cases.append((f"clean_tq_{k}", "clean", clean_tq))
        cases.append((f"clean_echoes_{k}", "clean", clean_echoes))

    lines_e = clean_echoes.splitlines(keepends=True)
    jump_idxs = [i for i, ln in enumerate(lines_e) if re.search(r"^\s*jump\s+\w+", ln)]
    for k in range(10):
        idx = jump_idxs[k % len(jump_idxs)]
        ml = list(lines_e)
        ml[idx] = re.sub(r"\bjump\s+(\w+)", rf"jump broken_gt_{k}", ml[idx])
        cases.append((f"bj_{k}", "broken_jump", "".join(ml)))

    for k in range(10):
        depth = (k % 5) + 1
        sc = ['label start:\n    menu:\n        "Main":\n            jump end_ok\n        "Detour":\n            jump hop_0\n\n']
        for d in range(depth):
            nxt = f"hop_{d+1}" if d < depth - 1 else f"trap_{k}"
            sc.append(f'label hop_{d}:\n    "Step {d}"\n    jump {nxt}\n\n')
        sc.append(f'label trap_{k}:\n    "Trapped here with no transition."\n\nlabel end_ok:\n    "Done."\n    return\n')
        cases.append((f"de_{k}", "dead_end", "".join(sc)))

    for k in range(10):
        sc = clean_echoes + f'\nlabel orphan_gt_{k}:\n    "Hidden unreachable text {k}."\n    return\n'
        cases.append((f"unreach_{k}", "unreachable_node", sc))

    metrics = {m: {"tp": 0, "fp": 0, "fn": 0, "tn": 0, "correct": []} for m in ["B1_Lint", "B2_Explore100", "Proposed_Graph"]}

    for _cid, gt_type, script_txt in cases:
        files = {"script.rpy": script_txt}
        has_defect = gt_type != "clean"

        p = RenPyParser()
        lbls = p.parse_scripts(files)
        b = GraphBuilder()
        b.build_graph(lbls, p.all_label_names)
        an = ReachabilityAnalyzer(b.graph)
        rep = an.analyze(labels=lbls, global_vars=p.global_variables)
        det = {a["type"] for a in rep["anomalies"]}
        matched = bool(det & {"unreachable_node", "unreachable_ending"}) if gt_type == "unreachable_node" else (gt_type in det)

        if has_defect:
            metrics["Proposed_Graph"]["tp" if matched else "fn"] += 1
        else:
            metrics["Proposed_Graph"]["tn" if not det else "fp"] += 1
        metrics["Proposed_Graph"]["correct"].append(1 if (matched if has_defect else not det) else 0)

        b1 = run_b1_syntactic_lint(files)
        b1_hit = (gt_type == "broken_jump" and b1["broken_jumps_detected"] > 0)
        b1_fp = (not has_defect and b1["broken_jumps_detected"] > 0)
        if has_defect:
            metrics["B1_Lint"]["tp" if b1_hit else "fn"] += 1
        else:
            metrics["B1_Lint"]["tn" if not b1_fp else "fp"] += 1
        metrics["B1_Lint"]["correct"].append(1 if (b1_hit if has_defect else not b1_fp) else 0)

        b2 = run_b2_random_walk(b.graph, an.start_node, k_rollouts=100, seed=42)
        if has_defect:
            b2_hit = (len(b2["hit_broken_set"]) > 0 if gt_type == "broken_jump" else (len(b2["hit_dead_ends_set"]) > 0 if gt_type == "dead_end" else False))
            metrics["B2_Explore100"]["tp" if b2_hit else "fn"] += 1
            metrics["B2_Explore100"]["correct"].append(1 if b2_hit else 0)
        else:
            metrics["B2_Explore100"]["tn"] += 1
            metrics["B2_Explore100"]["correct"].append(1)

    out = {}
    for m, d in metrics.items():
        tp, fp, fn, tn = d["tp"], d["fp"], d["fn"], d["tn"]
        prec = tp / (tp + fp) * 100.0 if (tp + fp) else 100.0
        rec = tp / (tp + fn) * 100.0 if (tp + fn) else 0.0
        f1 = 2 * prec * rec / (prec + rec) if (prec + rec) else 0.0
        out[m] = {
            "tp": tp, "fp": fp, "fn": fn, "tn": tn,
            "precision": round(prec, 2), "recall": round(rec, 2), "f1": round(f1, 2),
            "accuracy_pct": round(sum(d["correct"]) / len(cases) * 100.0, 2),
        }
    prop_c = metrics["Proposed_Graph"]["correct"]
    for bname in ["B1_Lint", "B2_Explore100"]:
        bc = metrics[bname]["correct"]
        out[f"mcnemar_vs_{bname}"] = mcnemar_exact(
            sum(1 for a, x in zip(prop_c, bc) if a == 1 and x == 1),
            sum(1 for a, x in zip(prop_c, bc) if a == 1 and x == 0),
            sum(1 for a, x in zip(prop_c, bc) if a == 0 and x == 1),
            sum(1 for a, x in zip(prop_c, bc) if a == 0 and x == 0),
        )
    return out


def compute_corpus_stats(rows: List[Dict[str, Any]]) -> Dict[str, Any]:
    tiers = {}
    for t in ["Small", "Medium", "Large"]:
        sub = [r for r in rows if r["tier"] == t]
        tiers[t] = {
            "n": len(sub),
            "nrr_med": round(float(np.median([r["nrr"] for r in sub])), 2),
            "ecr_med": round(float(np.median([r["ecr"] for r in sub])), 2),
            "def_med": round(float(np.median([r["broken_jumps"] + r["dead_ends"] for r in sub])), 2),
        }
    g_s = [r["nrr"] for r in rows if r["tier"] == "Small"]
    g_m = [r["nrr"] for r in rows if r["tier"] == "Medium"]
    g_l = [r["nrr"] for r in rows if r["tier"] == "Large"]
    kw_nrr = stats.kruskal(g_s, g_m, g_l)
    kw_ecr = stats.kruskal(
        [r["ecr"] for r in rows if r["tier"] == "Small"],
        [r["ecr"] for r in rows if r["tier"] == "Medium"],
        [r["ecr"] for r in rows if r["tier"] == "Large"],
    )
    mw_sl = stats.mannwhitneyu(g_s, g_l, alternative="two-sided")
    cliff_sl = (2 * float(mw_sl.statistic)) / (len(g_s) * len(g_l)) - 1.0
    mw_sm = stats.mannwhitneyu(g_s, g_m, alternative="two-sided")

    nodes = [r["nodes"] for r in rows]
    elems = [r["nodes"] + r["edges"] for r in rows]
    nrrs = [r["nrr"] for r in rows]
    ecrs = [r["ecr"] for r in rows]
    defs = [r["broken_jumps"] + r["dead_ends"] for r in rows]
    sp_nrr = stats.spearmanr(nodes, nrrs)
    sp_def = stats.spearmanr(nodes, defs)

    b1_def = [r["b1_lint_defects"] for r in rows]
    b2_def = [r["b2_rw_defects"] for r in rows]
    b2_nrr = [r["b2_rw_nrr"] for r in rows]
    b2_ecr = [r["b2_rw_ecr"] for r in rows]

    w_b1 = stats.wilcoxon(defs, b1_def, zero_method="wilcox")
    w_b2 = stats.wilcoxon(defs, b2_def, zero_method="wilcox")
    w_nrr = stats.wilcoxon(nrrs, b2_nrr, zero_method="wilcox")
    w_ecr = stats.wilcoxon(ecrs, b2_ecr, zero_method="wilcox")
    ols = stats.linregress(elems, [r["topol_ms"] for r in rows])

    grade_c = sum(1 for r in rows if r["health_grade"] == "Grade C")
    grade_a = sum(1 for r in rows if r["health_grade"] == "Grade A")
    dead_proj = sum(1 for r in rows if r["nrr"] < 100.0)
    rep_proj = sum(1 for r in rows if (r["broken_jumps"] + r["dead_ends"]) > 0)

    return {
        "tiers": tiers,
        "kruskal_nrr": {"H": round(float(kw_nrr.statistic), 4), "p": float(kw_nrr.pvalue)},
        "kruskal_ecr": {"H": round(float(kw_ecr.statistic), 4), "p": float(kw_ecr.pvalue)},
        "mw_small_large_nrr": {"U": float(mw_sl.statistic), "p": float(mw_sl.pvalue), "cliffs_delta": round(cliff_sl, 4)},
        "mw_small_med_nrr": {"U": float(mw_sm.statistic), "p": float(mw_sm.pvalue)},
        "spearman_nodes_nrr": {"rho": round(float(sp_nrr.statistic), 4), "p": float(sp_nrr.pvalue)},
        "spearman_nodes_defects": {"rho": round(float(sp_def.statistic), 4), "p": float(sp_def.pvalue)},
        "wilcoxon_def_vs_b1": {"W": float(w_b1.statistic), "p": float(w_b1.pvalue)},
        "wilcoxon_def_vs_b2": {"W": float(w_b2.statistic), "p": float(w_b2.pvalue)},
        "wilcoxon_nrr_vs_b2": {"W": float(w_nrr.statistic), "p": float(w_nrr.pvalue)},
        "wilcoxon_ecr_vs_b2": {"W": float(w_ecr.statistic), "p": float(w_ecr.pvalue)},
        "ols_runtime": {"slope_ms_per_elem": round(float(ols.slope), 5), "r2": round(float(ols.rvalue**2), 4), "p": float(ols.pvalue)},
        "wilson_cis": {
            "grade_c": {"k": grade_c, "n": len(rows), "pct": round(grade_c/len(rows)*100, 1), "ci95": wilson_ci(grade_c, len(rows))},
            "grade_a": {"k": grade_a, "n": len(rows), "pct": round(grade_a/len(rows)*100, 1), "ci95": wilson_ci(grade_a, len(rows))},
            "deadcode": {"k": dead_proj, "n": len(rows), "pct": round(dead_proj/len(rows)*100, 1), "ci95": wilson_ci(dead_proj, len(rows))},
            "repairable": {"k": rep_proj, "n": len(rows), "pct": round(rep_proj/len(rows)*100, 1), "ci95": wilson_ci(rep_proj, len(rows))},
        },
        "totals": {
            "nodes": sum(nodes), "edges": sum(r["edges"] for r in rows),
            "endings": sum(r["total_endings"] for r in rows), "topol_endings": sum(r["topol_endings"] for r in rows),
            "broken_jumps": sum(r["broken_jumps"] for r in rows), "dead_ends": sum(r["dead_ends"] for r in rows),
            "proposed_defects": sum(defs), "b1_defects": sum(b1_def), "b2_defects": sum(b2_def),
            "mean_nrr": round(float(np.mean(nrrs)), 2), "b2_mean_nrr": round(float(np.mean(b2_nrr)), 2),
            "mean_ecr": round(float(np.mean(ecrs)), 2), "b2_mean_ecr": round(float(np.mean(b2_ecr)), 2),
            "mean_ms": round(float(np.mean([r["topol_ms"] for r in rows])), 2),
            "max_ms": round(float(np.max([r["topol_ms"] for r in rows])), 2),
        },
    }


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--data", default=find_data_json())
    parser.add_argument("--out", default=os.path.join(SCRIPT_DIR, "paper1_results.json"))
    args = parser.parse_args()

    gt40 = evaluate_ground_truth_40()
    data_path = args.data if os.path.exists(args.data) else find_data_json()
    raw = json.load(open(data_path, encoding="utf-8"))
    rows = raw["corpus_28"]
    cstats = compute_corpus_stats(rows)
    puchalski = raw.get("external_puchalski_2026", {})

    # Also verify live open-source reference samples directly on disk
    samples_check = {}
    for slug in ["the_question", "echoes_pre_fix", "echoes_post_fix"]:
        try:
            sp = find_sample_script(slug)
        except FileNotFoundError:
            sp = ""
        if sp and os.path.exists(sp):
            p = RenPyParser()
            lbls = p.parse_scripts({"script.rpy": open(sp, encoding="utf-8").read()})
            b = GraphBuilder()
            b.build_graph(lbls, p.all_label_names)
            an = ReachabilityAnalyzer(b.graph)
            rep = an.analyze(labels=lbls, global_vars=p.global_variables)
            m = rep["metrics"]
            samples_check[slug] = {
                "nodes": m["total_nodes"],
                "edges": m["total_edges"],
                "nrr": m["node_reachability_rate"],
                "ecr": m["ending_coverage_rate"],
                "broken_jumps": m["broken_jumps_count"],
                "dead_ends": m["dead_ends_count"],
            }

    out = {"paper1_gt40": gt40, "corpus_stats": cstats, "corpus_28": rows, "external_puchalski_2026": puchalski, "live_samples": samples_check}
    with open(args.out, "w", encoding="utf-8") as f:
        json.dump(out, f, indent=2)
    print("GT-40:", json.dumps(gt40, indent=2))
    print("CORPUS_STATS:", json.dumps(cstats, indent=2))
    print("LIVE_SAMPLES:", json.dumps(samples_check, indent=2))


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""
Paper 2 Replication & Statistical Evaluation Script
---------------------------------------------------
Reproduces all semantic verification metrics (FRR, DSVR, IGD), controlled
GT-40 Semantic Ground-Truth baseline comparisons (B1 Pure Topological, B2 Stateful
Exploratory K=200, Proposed Interval Abstract Interpretation), and OLS/Spearman/Wilson
statistics across 28 production visual novels.
"""
import argparse
import json
import math
import os
import random
import re
import sys
import time
from typing import Any, Dict, List, Set, Tuple

import numpy as np
from scipy import stats

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
for _cand in [SCRIPT_DIR, os.path.abspath(os.path.join(SCRIPT_DIR, "..")), os.path.abspath(os.path.join(SCRIPT_DIR, "..", ".."))]:
    if os.path.isdir(os.path.join(_cand, "engine")) and _cand not in sys.path:
        sys.path.insert(0, _cand)
REPO_ROOT = os.path.abspath(os.path.join(SCRIPT_DIR, ".."))

from engine.parser import RenPyParser
from engine.graph_builder import GraphBuilder
from engine.analyzer import ReachabilityAnalyzer
from engine.state_evaluator import StateEvaluator


def find_sample_script(slug: str) -> str:
    for base in [SCRIPT_DIR, REPO_ROOT]:
        for sub in ["samples", "saved_projects"]:
            p = os.path.join(base, sub, slug, "scripts", "script.rpy")
            if os.path.exists(p):
                return p
    return ""


def find_data_json() -> str:
    for base in [SCRIPT_DIR, REPO_ROOT]:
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


def mcnemar_exact(both1: int, prop_only: int, base_only: int, both0: int) -> Dict[str, Any]:
    n_disc = prop_only + base_only
    if n_disc == 0:
        return {"n_disc": 0, "prop_only": 0, "base_only": 0, "p_value": 1.0}
    res = stats.binomtest(min(prop_only, base_only), n_disc, 0.5, alternative="two-sided")
    return {"n_disc": n_disc, "prop_only": prop_only, "base_only": base_only, "p_value": float(res.pvalue)}


def run_b2_stateful_explore(scripts: Dict[str, str], k_rollouts: int = 200, max_depth: int = 80, seed: int = 42) -> Dict[str, Any]:
    t0 = time.perf_counter()
    rng = random.Random(seed)
    parser = RenPyParser()
    labels = parser.parse_scripts(scripts)
    builder = GraphBuilder()
    builder.build_graph(labels, parser.all_label_names)
    g = builder.graph
    start_node = "label:start" if g.has_node("label:start") else (list(g.nodes)[0] if g.nodes else None)

    cond_edges = [(u, v, d.get("condition")) for u, v, d in g.edges(data=True)
                  if d.get("condition") and d.get("condition") != "else"]
    satisfied = set()
    reached_src = set()

    if start_node:
        for _ in range(k_rollouts):
            curr = start_node
            env: Dict[str, int] = {gv: 0 for gv in parser.global_variables}
            for _step in range(max_depth):
                if curr.startswith("label:"):
                    lbl = labels.get(curr.split("label:", 1)[1])
                    if lbl:
                        for vm in getattr(lbl, "variables_modified", []):
                            m_inc = re.match(r"([a-zA-Z0-9_]+)\s*\+=\s*(\d+)", vm)
                            m_set = re.match(r"([a-zA-Z0-9_]+)\s*=\s*(\d+)", vm)
                            if m_inc:
                                env[m_inc.group(1)] = env.get(m_inc.group(1), 0) + int(m_inc.group(2))
                            elif m_set:
                                env[m_set.group(1)] = int(m_set.group(2))
                succs = list(g.successors(curr))
                if not succs:
                    break
                feasible = []
                for nxt in succs:
                    cond = (g.get_edge_data(curr, nxt) or {}).get("condition")
                    if cond and cond != "else":
                        reached_src.add(curr)
                        m_g = re.search(r"([a-zA-Z0-9_]+)\s*(>=|>|==)\s*(\d+)", cond)
                        if m_g:
                            vn, op, req = m_g.group(1), m_g.group(2), int(m_g.group(3))
                            cur_v = env.get(vn, 0)
                            ok = (cur_v >= req) if op == ">=" else ((cur_v > req) if op == ">" else (cur_v == req))
                            if ok:
                                satisfied.add((curr, nxt, cond))
                                feasible.append(nxt)
                        else:
                            satisfied.add((curr, nxt, cond))
                            feasible.append(nxt)
                    else:
                        feasible.append(nxt)
                if not feasible:
                    break
                curr = rng.choice(feasible)

    suspected = [(u, v, cond) for u, v, cond in cond_edges if u in reached_src and (u, v, cond) not in satisfied]
    return {"suspected_infeasible": suspected, "time_ms": round((time.perf_counter() - t0) * 1000.0, 3)}


def evaluate_semantic_gt40() -> Dict[str, Any]:
    cases = []
    for k in range(15):
        gain = (k % 3) * 5 + 5
        req = gain + ((k % 4) + 1) * 10
        txt = (
            f"default power = 0\n\nlabel start:\n    menu:\n"
            f'        "Train":\n            $ power += {gain}\n            jump gate\n'
            f'        "Rest":\n            jump gate\n\n'
            f'label gate:\n    menu:\n        "Normal":\n            jump end_norm\n'
            f'        "Secret" if power >= {req}:\n            jump end_sec\n\n'
            f"label end_norm:\n    return\nlabel end_sec:\n    return\n"
        )
        cases.append((f"inf_{k}", True, txt))

    for k in range(15):
        txt = (
            f'label start:\n    menu:\n        "Path A":\n            jump check\n\n'
            f"label check:\n    if secret_flag_{k} >= 1:\n        jump end_sec\n    else:\n        jump end_norm\n\n"
            f"label end_norm:\n    return\nlabel end_sec:\n    return\n"
        )
        cases.append((f"deadvar_{k}", True, txt))

    for k in range(10):
        req = 6
        parts = ["default score = 0\n\nlabel start:\n    jump ch_0\n\n"]
        for s in range(req):
            nxt = f"ch_{s+1}" if s < req - 1 else "final_gate"
            parts.append(
                f"label ch_{s}:\n    menu:\n"
                f'        "Cautious":\n            $ score += 1\n            jump {nxt}\n'
                f'        "Skip A":\n            jump {nxt}\n'
                f'        "Skip B":\n            jump {nxt}\n'
                f'        "Skip C":\n            jump {nxt}\n\n'
            )
        parts.append(
            f'label final_gate:\n    menu:\n        "Normal":\n            jump end_norm\n'
            f'        "True" if score >= {req}:\n            jump end_true\n\n'
            f"label end_norm:\n    return\nlabel end_true:\n    return\n"
        )
        cases.append((f"feas_{k}", False, "".join(parts)))

    metrics = {m: {"tp": 0, "fp": 0, "fn": 0, "tn": 0, "correct": []}
               for m in ["B1_Topological", "B2_StatefulExplore200", "Proposed_Interval"]}

    for _cid, is_def, txt in cases:
        files = {"script.rpy": txt}
        p = RenPyParser()
        lbls = p.parse_scripts(files)
        b = GraphBuilder()
        b.build_graph(lbls, p.all_label_names)
        an = ReachabilityAnalyzer(b.graph)
        an.analyze(labels=lbls, global_vars=p.global_variables)
        ev = StateEvaluator(lbls, p.global_variables)
        sem = ev.evaluate(b.graph, "start", an.reachable_nodes)
        found = len(sem["semantic_anomalies"]) > 0

        if is_def:
            metrics["Proposed_Interval"]["tp" if found else "fn"] += 1
        else:
            metrics["Proposed_Interval"]["tn" if not found else "fp"] += 1
        metrics["Proposed_Interval"]["correct"].append(1 if (found == is_def) else 0)

        if is_def:
            metrics["B1_Topological"]["fn"] += 1
        else:
            metrics["B1_Topological"]["tn"] += 1
        metrics["B1_Topological"]["correct"].append(0 if is_def else 1)

        b2 = run_b2_stateful_explore(files, k_rollouts=200, seed=42)
        b2_found = len(b2["suspected_infeasible"]) > 0
        if is_def:
            metrics["B2_StatefulExplore200"]["tp" if b2_found else "fn"] += 1
        else:
            metrics["B2_StatefulExplore200"]["tn" if not b2_found else "fp"] += 1
        metrics["B2_StatefulExplore200"]["correct"].append(1 if (b2_found == is_def) else 0)

    out = {}
    for m, d in metrics.items():
        tp, fp, fn, tn = d["tp"], d["fp"], d["fn"], d["tn"]
        prec = tp / (tp + fp) * 100.0 if (tp + fp) else 100.0
        rec = tp / (tp + fn) * 100.0 if (tp + fn) else 0.0
        f1 = 2 * prec * rec / (prec + rec) if (prec + rec) else 0.0
        out[m] = {"tp": tp, "fp": fp, "fn": fn, "tn": tn,
                  "precision": round(prec, 2), "recall": round(rec, 2), "f1": round(f1, 2),
                  "accuracy_pct": round(sum(d["correct"]) / len(cases) * 100.0, 2)}
    pc = metrics["Proposed_Interval"]["correct"]
    for bn in ["B1_Topological", "B2_StatefulExplore200"]:
        bc = metrics[bn]["correct"]
        out[f"mcnemar_vs_{bn}"] = mcnemar_exact(
            sum(1 for a, x in zip(pc, bc) if a == 1 and x == 1),
            sum(1 for a, x in zip(pc, bc) if a == 1 and x == 0),
            sum(1 for a, x in zip(pc, bc) if a == 0 and x == 1),
            sum(1 for a, x in zip(pc, bc) if a == 0 and x == 0),
        )
    return out


def compute_semantic_stats(rows: List[Dict[str, Any]]) -> Dict[str, Any]:
    elems = [r["nodes"] + r["edges"] for r in rows]
    sem_ms = [r["sem_ms"] for r in rows]
    vars_c = [r["total_vars"] for r in rows]
    sem_anom = [r["infeasible_guards"] + r["dead_var_checks"] for r in rows]
    ols = stats.linregress(elems, sem_ms)
    sp_v = stats.spearmanr(vars_c, sem_anom)

    proj_anom = sum(1 for r in rows if (r["infeasible_guards"] + r["dead_var_checks"]) > 0)
    proj_ig = sum(1 for r in rows if r["infeasible_guards"] > 0)
    top_end = sum(r["topol_endings"] for r in rows)
    sem_end = sum(r["sem_endings"] for r in rows)

    return {
        "n_projects": len(rows),
        "totals": {
            "nodes": sum(r["nodes"] for r in rows),
            "edges": sum(r["edges"] for r in rows),
            "total_endings": sum(r["total_endings"] for r in rows),
            "topol_endings": top_end,
            "sem_endings": sem_end,
            "ending_inflation_pct": round((top_end - sem_end) / max(1, top_end) * 100.0, 2),
            "max_frr_pct": round(max(r["frr"] for r in rows), 2),
            "mean_frr_pct": round(float(np.mean([r["frr"] for r in rows])), 2),
            "total_vars": sum(vars_c),
            "distinct_dead_vars": sum(r["distinct_dead_vars"] for r in rows),
            "dead_var_checks": sum(r["dead_var_checks"] for r in rows),
            "mean_dsvr_pct": round(float(np.mean([r["dsvr"] for r in rows])), 2),
            "reachable_guards": sum(r["reachable_guards"] for r in rows),
            "infeasible_guards": sum(r["infeasible_guards"] for r in rows),
            "mean_igd_pct": round(float(np.mean([r["igd"] for r in rows])), 2),
            "total_sem_anomalies": sum(sem_anom),
            "mean_sem_ms": round(float(np.mean(sem_ms)), 2),
            "max_sem_ms": round(float(np.max(sem_ms)), 2),
        },
        "ols_latency": {"slope_ms_per_elem": round(float(ols.slope), 6), "r2": round(float(ols.rvalue**2), 4), "p": float(ols.pvalue)},
        "spearman_vars_vs_anom": {"rho": round(float(sp_v.statistic), 4), "p": float(sp_v.pvalue)},
        "wilson_cis": {
            "proj_with_sem_anom": {"k": proj_anom, "n": len(rows), "pct": round(proj_anom / len(rows) * 100, 1), "ci95": wilson_ci(proj_anom, len(rows))},
            "proj_with_infeas_guard": {"k": proj_ig, "n": len(rows), "pct": round(proj_ig / len(rows) * 100, 1), "ci95": wilson_ci(proj_ig, len(rows))},
        },
    }


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", default=find_data_json())
    ap.add_argument("--out", default=os.path.join(SCRIPT_DIR, "paper2_results.json"))
    args = ap.parse_args()

    raw = json.load(open(args.data, encoding="utf-8"))
    rows = raw["corpus_28"]
    gt40_sem = evaluate_semantic_gt40()
    sem_stats = compute_semantic_stats(rows)

    controlled = {}
    for slug in ["the_question", "echoes_pre_fix", "echoes_post_fix"]:
        sp = find_sample_script(slug)
        if sp and os.path.exists(sp):
            t0 = time.perf_counter()
            p = RenPyParser()
            lbls = p.parse_scripts({"script.rpy": open(sp, encoding="utf-8").read()})
            b = GraphBuilder()
            b.build_graph(lbls, p.all_label_names)
            an = ReachabilityAnalyzer(b.graph)
            rep = an.analyze(labels=lbls, global_vars=p.global_variables)
            import networkx as nx
            ev = StateEvaluator(lbls, p.global_variables)
            sem = ev.evaluate(b.graph, "start", an.reachable_nodes)
            ms = round((time.perf_counter() - t0) * 1000.0, 2)
            all_vars = p.variables_written | p.variables_read | p.global_variables
            cond_edges = [(u, vn) for u, vn, d in b.graph.edges(data=True)
                          if u in an.reachable_nodes and d.get("condition") and d.get("condition") != "else"]
            dvc = [s for s in sem["semantic_anomalies"] if s["type"] == "dead_variable_check"]
            infg = [s for s in sem["semantic_anomalies"] if s["type"] == "infeasible_path"]
            ddv = {s.get("variable_context", {}).get("variable", "") for s in dvc} - {""}
            g_sem = b.graph.copy()
            for a in infg:
                nid, cstr = a["node_id"], a.get("node_name", "")
                if g_sem.has_node(nid):
                    for u, v, ed in list(g_sem.out_edges(nid, data=True)):
                        ec = (ed.get("condition") or "").strip()
                        if ec and (ec == cstr or cstr in ec or ec in cstr):
                            g_sem.remove_edge(u, v)
            s_nd = "label:start" if g_sem.has_node("label:start") else None
            r_sem = (set(nx.descendants(g_sem, s_nd)) | {s_nd}) if s_nd else set()
            end_all = {n for n, nd in b.graph.nodes(data=True) if nd.get("is_ending", False)}
            m_top = rep["metrics"]
            top_end = len(end_all & an.reachable_nodes)
            sem_end = len(end_all & r_sem)
            controlled[slug] = {
                "nodes": m_top["total_nodes"],
                "edges": m_top["total_edges"],
                "topol_endings": top_end,
                "sem_endings": sem_end,
                "frr_pct": round((top_end - sem_end) / top_end * 100.0, 2) if top_end else 0.0,
                "total_vars": len(all_vars),
                "distinct_dead_vars": len(ddv),
                "dsvr_pct": round(len(ddv) / len(all_vars) * 100.0, 2) if all_vars else 0.0,
                "reachable_guards": len(cond_edges),
                "infeasible_guards": len(infg),
                "igd_pct": round(len(infg) / len(cond_edges) * 100.0, 2) if cond_edges else 0.0,
                "total_ms": ms,
            }

    out = {"paper2_gt40_semantic": gt40_sem, "semantic_stats": sem_stats, "corpus_28": rows, "controlled_samples": controlled}
    with open(args.out, "w", encoding="utf-8") as f:
        json.dump(out, f, indent=2)
    print("GT40_SEMANTIC:", json.dumps(gt40_sem, indent=2))
    print("SEMANTIC_STATS:", json.dumps(sem_stats, indent=2))
    print("CONTROLLED:", json.dumps(controlled, indent=2))


if __name__ == "__main__":
    main()

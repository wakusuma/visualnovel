"""
Automated Batch Harvester & Empirical Taxonomy Evaluator for Ren'Py Visual Novel Games.
Processes multiple visual novel archives/scripts, classifies findings into a
3-Tier Narrative Bug Taxonomy, and outputs empirical research data (Markdown & CSV).
"""

import os
import csv
import json
import time
from typing import Dict, List, Any, Optional
from engine.extractor import RenPyExtractor
from engine.parser import RenPyParser
from engine.graph_builder import GraphBuilder
from engine.analyzer import ReachabilityAnalyzer

class EmpiricalTaxonomyClassifier:
    """
    Classifies software testing anomalies in branching visual novels into
    a rigorous 3-Tier Software Engineering Taxonomy:
    - Tier 1: Structural & Topological Defects (Graph Connectivity)
    - Tier 2: Semantic & State Infeasibility (Variable & Guard Constraints)
    - Tier 3: Narrative & Player Experience Impact (Functional Completeness/Softlock)
    """

    TAXONOMY_MAP = {
        "dead_end": {
            "tier": "Tier 1: Structural Topology",
            "code": "T1-SE-01",
            "category": "Dangling Non-Terminal (Softlock)",
            "impact_tier": "Tier 3: Critical UX Breakdown"
        },
        "broken_jump": {
            "tier": "Tier 1: Structural Topology",
            "code": "T1-SE-02",
            "category": "Broken Reference / Undefined Label",
            "impact_tier": "Tier 3: Runtime Crash"
        },
        "unreachable_ending": {
            "tier": "Tier 1: Structural Topology",
            "code": "T1-SE-03",
            "category": "Disconnected Terminal Node",
            "impact_tier": "Tier 3: Incomplete Functional Narrative"
        },
        "unreachable_node": {
            "tier": "Tier 1: Structural Topology",
            "code": "T1-SE-04",
            "category": "Orphan Narrative Scene (Dead Code)",
            "impact_tier": "Tier 3: Asset Redundancy"
        },
        "infeasible_path": {
            "tier": "Tier 2: Semantic & State Infeasibility",
            "code": "T2-SM-01",
            "category": "Unachievable Guard Threshold",
            "impact_tier": "Tier 3: Illusory Branch / Blocked Ending"
        },
        "dead_variable_check": {
            "tier": "Tier 2: Semantic & State Infeasibility",
            "code": "T2-SM-02",
            "category": "Uninitialized / Dead State Guard",
            "impact_tier": "Tier 3: Unpredictable Flow Evaluation"
        },
        "unsatisfiable_condition": {
            "tier": "Tier 2: Semantic & State Infeasibility",
            "code": "T2-SM-03",
            "category": "Contradictory Guard Condition",
            "impact_tier": "Tier 3: Statically Dead Branch"
        }
    }

    @classmethod
    def classify_anomaly(cls, anomaly_type: str) -> Dict[str, str]:
        return cls.TAXONOMY_MAP.get(anomaly_type, {
            "tier": "Tier 1: Unclassified Structural",
            "code": "T1-GEN",
            "category": "General Logistical Defect",
            "impact_tier": "Tier 3: Minor Defect"
        })

class BatchBenchmarkRunner:
    """
    Automated batch runner for processing a corpus of visual novel games.
    """

    def __init__(self, output_dir: str = "batch_benchmark_results"):
        self.output_dir = output_dir
        os.makedirs(self.output_dir, exist_ok=True)
        self.results: List[Dict[str, Any]] = []

    def run_benchmark_on_dataset(self, game_catalog: List[Dict[str, Any]]) -> Dict[str, Any]:
        """
        game_catalog format:
        [
            {"title": "The Question", "scripts": {"script.rpy": "content..."}},
            {"title": "Echoes (Pre-Fix)", "scripts": {"script.rpy": "content..."}},
            ...
        ]
        """
        self.results.clear()
        start_time = time.time()

        for game in game_catalog:
            title = game.get("title", "Untitled Game")
            scripts = game.get("scripts", {})

            # 1. Parse
            parser = RenPyParser()
            labels = parser.parse_scripts(scripts)

            # 2. Build Graph
            builder = GraphBuilder()
            graph = builder.build_graph(labels, parser.all_label_names)

            # 3. Analyze Reachability
            analyzer = ReachabilityAnalyzer(graph)
            report = analyzer.analyze(labels=labels, global_vars=parser.global_variables)

            m = report["metrics"]
            anomalies = report["anomalies"]

            # 4. Classify Anomalies through Taxonomy
            tax_counts = {
                "T1_structural": 0,
                "T2_semantic": 0,
                "dead_ends": m.get("dead_ends_count", 0),
                "broken_jumps": m.get("broken_jumps_count", 0),
                "unreachable_endings": m.get("unreached_endings", 0),
                "infeasible_paths": 0
            }

            for a in anomalies:
                a_type = a.get("type", "")
                tax_info = EmpiricalTaxonomyClassifier.classify_anomaly(a_type)
                a["taxonomy"] = tax_info

                if "Tier 1" in tax_info["tier"]:
                    tax_counts["T1_structural"] += 1
                elif "Tier 2" in tax_info["tier"]:
                    tax_counts["T2_semantic"] += 1

                if a_type == "infeasible_path":
                    tax_counts["infeasible_paths"] += 1

            self.results.append({
                "game_title": title,
                "total_nodes": m.get("total_nodes", 0),
                "total_edges": m.get("total_edges", 0),
                "cyclomatic_complexity": m.get("cyclomatic_complexity", 0),
                "node_reachability_rate": m.get("node_reachability_rate", 0.0),
                "ending_coverage_rate": m.get("ending_coverage_rate", 0.0),
                "functional_correctness": m.get("functional_correctness", 0.0),
                "health_grade": m.get("health_grade", "-"),
                "total_anomalies": len(anomalies),
                "dead_ends": tax_counts["dead_ends"],
                "broken_jumps": tax_counts["broken_jumps"],
                "unreachable_endings": tax_counts["unreachable_endings"],
                "t1_structural_defects": tax_counts["T1_structural"],
                "t2_semantic_defects": tax_counts["T2_semantic"],
                "anomalies_detail": anomalies
            })

        duration = round(time.time() - start_time, 2)
        summary = self._generate_summary_statistics()
        summary["execution_duration_sec"] = duration

        # Export reports
        self._export_csv()
        markdown_report = self._export_markdown(summary)

        return {
            "summary": summary,
            "results": self.results,
            "markdown_report": markdown_report
        }

    def _generate_summary_statistics(self) -> Dict[str, Any]:
        if not self.results:
            return {}

        n = len(self.results)
        total_nodes = sum(r["total_nodes"] for r in self.results)
        total_anomalies = sum(r["total_anomalies"] for r in self.results)
        avg_nrr = round(sum(r["node_reachability_rate"] for r in self.results) / n, 2)
        avg_ecr = round(sum(r["ending_coverage_rate"] for r in self.results) / n, 2)
        avg_complexity = round(sum(r["cyclomatic_complexity"] for r in self.results) / n, 2)

        return {
            "total_games_tested": n,
            "total_nodes_analyzed": total_nodes,
            "total_anomalies_detected": total_anomalies,
            "average_nrr": avg_nrr,
            "average_ecr": avg_ecr,
            "average_cyclomatic_complexity": avg_complexity,
            "defect_density_per_100_nodes": round((total_anomalies / (total_nodes or 1)) * 100, 2)
        }

    def _export_csv(self):
        csv_path = os.path.join(self.output_dir, "empirical_benchmark.csv")
        fields = [
            "game_title", "total_nodes", "total_edges", "cyclomatic_complexity",
            "node_reachability_rate", "ending_coverage_rate", "functional_correctness",
            "health_grade", "total_anomalies", "dead_ends", "broken_jumps",
            "unreachable_endings", "t1_structural_defects", "t2_semantic_defects"
        ]
        with open(csv_path, "w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=fields, extrasaction="ignore")
            writer.writeheader()
            for r in self.results:
                writer.writerow(r)

    def _export_markdown(self, summary: Dict[str, Any]) -> str:
        md_lines = [
            "# Laporan Studi Empiris Pengujian Keterjangkauan Visual Novel",
            f"**Tanggal Pengujian:** {time.strftime('%Y-%m-%d %H:%M:%S')}  ",
            f"**Total Game Diuji:** {summary.get('total_games_tested', 0)}  ",
            f"**Total Simpul Teranalisis:** {summary.get('total_nodes_analyzed', 0)}  ",
            f"**Rata-rata Node Reachability Rate (NRR):** {summary.get('average_nrr', 0)}%  ",
            f"**Rata-rata Ending Coverage Rate (ECR):** {summary.get('average_ecr', 0)}%  ",
            f"**Defect Density:** {summary.get('defect_density_per_100_nodes', 0)} anomali per 100 node\n",
            "---",
            "## Tabel Komparasi Empiris Antar-Game\n",
            "| Objek Game | Nodes | Edges | M (Kompleksitas) | NRR (%) | ECR (%) | Mutu ISO | T1 (Struktural) | T2 (Semantik) | Total Cacat |",
            "| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |"
        ]

        for r in self.results:
            md_lines.append(
                f"| **{r['game_title']}** | {r['total_nodes']} | {r['total_edges']} | {r['cyclomatic_complexity']} | "
                f"{r['node_reachability_rate']}% | {r['ending_coverage_rate']}% | {r['health_grade']} | "
                f"{r['t1_structural_defects']} | {r['t2_semantic_defects']} | **{r['total_anomalies']}** |"
            )

        md_path = os.path.join(self.output_dir, "empirical_benchmark.md")
        report_text = "\n".join(md_lines)
        with open(md_path, "w", encoding="utf-8") as f:
            f.write(report_text)

        return report_text

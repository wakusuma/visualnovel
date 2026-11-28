import networkx as nx
import statistics
from typing import Dict, List, Set, Any, Optional
from dataclasses import dataclass, asdict
from engine.repair import NarrativeRepairEngine
from engine.state_evaluator import StateEvaluator

@dataclass
class Anomaly:
    type: str # 'dead_end', 'unreachable_node', 'unreachable_ending', 'broken_jump', 'infeasible_path', 'dead_variable_check'
    severity: str # 'CRITICAL', 'HIGH', 'MEDIUM'
    node_id: str
    node_name: str
    file: str
    line: int
    description: str
    recommendation: str
    code_snippet: str = ""
    repair_patch: Optional[str] = None
    repair_title: Optional[str] = None
    suggested_fix: Optional[str] = None
    witness_path: Optional[str] = None
    taxonomy_category: Optional[str] = None

@dataclass
class EndingPathInfo:
    ending_id: str
    ending_name: str
    ending_type: str
    is_reachable: bool
    shortest_path_length: int
    shortest_path_nodes: List[str]
    shortest_path_labels: List[str]
    total_distinct_paths: int
    file: str
    line: int

class ReachabilityAnalyzer:
    """
    Automated Reachability Testing & Narrative Validation Engine.
    Executes graph algorithms (BFS, DFS, shortest path, simple paths),
    state-aware symbolic path condition checking, and automated repair synthesis.
    """

    def __init__(self, graph: nx.DiGraph):
        self.graph = graph
        self.start_node: Optional[str] = None
        self.reachable_nodes: Set[str] = set()
        self.unreachable_nodes: Set[str] = set()
        self.ending_nodes: Set[str] = set()
        self.reached_endings: Set[str] = set()
        self.unreached_endings: Set[str] = set()
        self.dead_end_nodes: Set[str] = set()
        self.broken_jump_nodes: Set[str] = set()
        self.anomalies: List[Anomaly] = []
        self.ending_paths: List[EndingPathInfo] = []

    def analyze(
        self,
        labels: Optional[Dict[str, Any]] = None,
        global_vars: Optional[Set[str]] = None,
        variables_written: Optional[Set[str]] = None,
        variables_read: Optional[Set[str]] = None,
        total_choices: int = 0,
        meaningful_choices: int = 0
    ) -> Dict[str, Any]:
        self.anomalies.clear()
        self.ending_paths.clear()

        # Initialize Automated Repair Engine
        all_labels = set(labels.keys()) if labels else set()
        repair_engine = NarrativeRepairEngine(all_labels=all_labels, graph=self.graph)

        # 1. Identify Start Node
        self._find_start_node()

        # 2. Identify All Endings
        self._find_endings()

        # 3. Identify Broken Jumps & Synthesize Fixes
        for node, data in self.graph.nodes(data=True):
            if data.get("node_type") == "broken_jump":
                self.broken_jump_nodes.add(node)
                target_name = data.get("name", "").replace("ERROR: ", "")
                repair = repair_engine.repair_broken_jump(
                    target_name=target_name,
                    file=data.get("file", "-"),
                    line=data.get("line", 0),
                    code_snippet=data.get("code_snippet", "")
                )
                w_path = repair_engine.generate_witness_path(self.start_node, node) if self.start_node else None

                self.anomalies.append(Anomaly(
                    type="broken_jump",
                    severity="CRITICAL",
                    node_id=node,
                    node_name=data.get("name", node),
                    file=data.get("file", "-"),
                    line=data.get("line", 0),
                    description=f"Jump ke label '{target_name}' gagal karena label tidak didefinisikan dalam naskah cerita.",
                    recommendation=repair.suggested_fix if repair else f"Perbaiki typo pada nama label atau deklarasikan 'label {target_name}:'.",
                    code_snippet=data.get("code_snippet", ""),
                    repair_patch=repair.diff_patch if repair else None,
                    repair_title=repair.title if repair else None,
                    suggested_fix=repair.suggested_fix if repair else None,
                    witness_path=w_path.reproduction_guide if w_path else None,
                    taxonomy_category="T1-SE-02: Broken Reference / Undefined Label"
                ))

        # 4. Traversal from Start (BFS Reachability)
        if self.start_node and self.graph.has_node(self.start_node):
            descendants = nx.descendants(self.graph, self.start_node)
            self.reachable_nodes = descendants | {self.start_node}
        else:
            self.reachable_nodes = set()

        all_nodes = set(self.graph.nodes())
        self.unreachable_nodes = all_nodes - self.reachable_nodes

        # 5. Classify Endings Reachability
        self.reached_endings = self.ending_nodes & self.reachable_nodes
        self.unreached_endings = self.ending_nodes - self.reachable_nodes

        for ending_id in self.unreached_endings:
            data = self.graph.nodes[ending_id]
            self.anomalies.append(Anomaly(
                type="unreachable_ending",
                severity="HIGH",
                node_id=ending_id,
                node_name=data.get("name", ending_id),
                file=data.get("file", "-"),
                line=data.get("line", 0),
                description=f"Ending '{data.get('name')}' tidak dapat dicapai dari titik mulai (label start) melalui pilihan apa pun.",
                recommendation="Pastikan ada opsi menu atau kondisi jump yang mengarah ke ending ini.",
                code_snippet=data.get("code_snippet", ""),
                taxonomy_category="T1-SE-03: Disconnected Terminal Node"
            ))

        # 6. Detect Dead-Ends (Reachable, out_degree == 0, not an ending, not broken jump)
        for node in self.reachable_nodes:
            if self.graph.out_degree(node) == 0:
                if node not in self.ending_nodes and node not in self.broken_jump_nodes:
                    self.dead_end_nodes.add(node)
                    data = self.graph.nodes[node]
                    repair = repair_engine.repair_dead_end(
                        node_id=node,
                        label_name=data.get("name", node),
                        file=data.get("file", "-"),
                        line=data.get("line", 0),
                        code_snippet=data.get("code_snippet", "")
                    )
                    w_path = repair_engine.generate_witness_path(self.start_node, node) if self.start_node else None

                    self.anomalies.append(Anomaly(
                        type="dead_end",
                        severity="CRITICAL",
                        node_id=node,
                        node_name=data.get("name", node),
                        file=data.get("file", "-"),
                        line=data.get("line", 0),
                        description=f"Jalur terputus (Dead-end) pada '{data.get('name')}': alur berhenti tanpa mencapai ending yang sah (potensi softlock).",
                        recommendation=repair.suggested_fix,
                        code_snippet=data.get("code_snippet", ""),
                        repair_patch=repair.diff_patch,
                        repair_title=repair.title,
                        suggested_fix=repair.suggested_fix,
                        witness_path=w_path.reproduction_guide if w_path else None,
                        taxonomy_category="T1-SE-01: Dangling Non-Terminal (Softlock)"
                    ))

        # 7. Unreachable Nodes (non-ending)
        for node in self.unreachable_nodes:
            if node not in self.ending_nodes and node not in self.broken_jump_nodes:
                data = self.graph.nodes[node]
                self.anomalies.append(Anomaly(
                    type="unreachable_node",
                    severity="MEDIUM",
                    node_id=node,
                    node_name=data.get("name", node),
                    file=data.get("file", "-"),
                    line=data.get("line", 0),
                    description=f"Node '{data.get('name')}' terisolasi: tidak memiliki jalur masuk yang valid dari start.",
                    recommendation="Periksa kembali naskah; sambungkan node ini ke dalam percabangan cerita atau hapus jika redundan.",
                    code_snippet=data.get("code_snippet", ""),
                    taxonomy_category="T1-SE-04: Orphan Narrative Scene (Dead Code)"
                ))

        # 8. State-Aware Path Condition Evaluation (Solution 1)
        if labels:
            state_evaluator = StateEvaluator(labels=labels, global_variables=global_vars or set())
            state_res = state_evaluator.evaluate(self.graph, self.start_node or "", self.reachable_nodes)
            for sem in state_res["semantic_anomalies"]:
                w_path = repair_engine.generate_witness_path(self.start_node or "", sem["node_id"]) if self.start_node else None
                repair = None
                if sem["type"] == "infeasible_path":
                    v_ctx = sem.get("variable_context", {})
                    repair = repair_engine.repair_infeasible_path(
                        node_id=sem["node_id"],
                        cond_expr=sem["node_name"],
                        var_name=v_ctx.get("variable", ""),
                        req_val=v_ctx.get("required", 0),
                        max_val=v_ctx.get("max_achievable", 0),
                        file=sem["file"],
                        line=sem["line"]
                    )

                tax_code = "T2-SM-01" if sem["type"] == "infeasible_path" else "T2-SM-02"
                self.anomalies.append(Anomaly(
                    type=sem["type"],
                    severity=sem["severity"],
                    node_id=sem["node_id"],
                    node_name=sem["node_name"],
                    file=sem["file"],
                    line=sem["line"],
                    description=sem["description"],
                    recommendation=repair.suggested_fix if repair else sem["recommendation"],
                    code_snippet=sem["code_snippet"],
                    repair_patch=repair.diff_patch if repair else None,
                    repair_title=repair.title if repair else None,
                    suggested_fix=repair.suggested_fix if repair else None,
                    witness_path=w_path.reproduction_guide if w_path else None,
                    taxonomy_category=f"{tax_code}: {sem['type']}"
                ))

        # 9. Compute Detailed Paths to Endings
        self._calculate_ending_paths()

        # 10. Compute Quantitative Metrics
        metrics = self._calculate_metrics(
            labels=labels,
            variables_written=variables_written,
            variables_read=variables_read,
            total_choices=total_choices,
            meaningful_choices=meaningful_choices
        )

        # 11. Format Vis.js Graph Data for Web Frontend
        vis_graph = self._export_vis_graph()

        return {
            "metrics": metrics,
            "anomalies": [asdict(a) for a in self.anomalies],
            "ending_paths": [asdict(p) for p in self.ending_paths],
            "vis_graph": vis_graph,
            "status": "PASS" if len(self.anomalies) == 0 else "FAIL"
        }

    def _find_start_node(self):
        # Look for label:start first
        if self.graph.has_node("label:start"):
            self.start_node = "label:start"
            return

        for node, data in self.graph.nodes(data=True):
            if data.get("node_type") == "start" or data.get("name") == "start":
                self.start_node = node
                return

        # Fallback: node with in_degree == 0
        zero_in = [n for n in self.graph.nodes() if self.graph.in_degree(n) == 0]
        if zero_in:
            self.start_node = zero_in[0]
        else:
            self.start_node = list(self.graph.nodes())[0] if self.graph.nodes() else None

    def _find_endings(self):
        self.ending_nodes.clear()
        for node, data in self.graph.nodes(data=True):
            if data.get("is_ending") is True or str(data.get("node_type", "")).startswith("ending"):
                self.ending_nodes.add(node)

    def _calculate_ending_paths(self):
        if not self.start_node or not self.graph.has_node(self.start_node):
            return

        for ending in self.ending_nodes:
            data = self.graph.nodes[ending]
            is_reach = ending in self.reachable_nodes

            shortest_nodes = []
            shortest_labels = []
            total_paths = 0

            if is_reach:
                try:
                    shortest_nodes = nx.shortest_path(self.graph, self.start_node, ending)
                    shortest_labels = [self.graph.nodes[n].get("name", n) for n in shortest_nodes]
                except Exception:
                    shortest_nodes = []
                    shortest_labels = []

                # Count distinct simple paths (limit cutoff and count to prevent freezing on large cyclic graphs)
                try:
                    all_paths_iter = nx.all_simple_paths(self.graph, self.start_node, ending, cutoff=15)
                    count = 0
                    for _ in all_paths_iter:
                        count += 1
                        if count >= 20:
                            break
                    total_paths = count
                except Exception:
                    total_paths = 1

            self.ending_paths.append(EndingPathInfo(
                ending_id=ending,
                ending_name=data.get("name", ending),
                ending_type=data.get("ending_type", "normal") or "normal",
                is_reachable=is_reach,
                shortest_path_length=len(shortest_nodes) - 1 if shortest_nodes else 0,
                shortest_path_nodes=shortest_nodes,
                shortest_path_labels=shortest_labels,
                total_distinct_paths=total_paths,
                file=data.get("file", "-"),
                line=data.get("line", 0)
            ))

    def _calculate_metrics(
        self,
        labels: Optional[Dict[str, Any]] = None,
        variables_written: Optional[Set[str]] = None,
        variables_read: Optional[Set[str]] = None,
        total_choices: int = 0,
        meaningful_choices: int = 0
    ) -> Dict[str, Any]:
        total_nodes = self.graph.number_of_nodes()
        total_edges = self.graph.number_of_edges()

        num_reachable = len(self.reachable_nodes)
        num_unreachable = len(self.unreachable_nodes)
        nrr = (num_reachable / total_nodes * 100) if total_nodes > 0 else 0.0

        total_endings = len(self.ending_nodes)
        reached_endings = len(self.reached_endings)
        ecr = (reached_endings / total_endings * 100) if total_endings > 0 else 100.0

        dead_ends_count = len(self.dead_end_nodes)
        broken_jumps_count = len(self.broken_jump_nodes)

        # Reachable Subgraph for Cyclomatic Complexity McCabe
        if self.reachable_nodes:
            sub = self.graph.subgraph(self.reachable_nodes)
            sub_e = sub.number_of_edges()
            sub_v = sub.number_of_nodes()
            cyclomatic_complexity = max(1, sub_e - sub_v + 2)
        else:
            cyclomatic_complexity = 1

        cyclomatic_density = round(cyclomatic_complexity / max(1, num_reachable), 2)

        # Choice Significance Index (CSI)
        if total_choices == 0 and labels:
            for lbl in labels.values():
                for menu in getattr(lbl, "menus", []):
                    for c in getattr(menu, "choices", []):
                        total_choices += 1
                        if c.target_jump or c.target_call or c.is_return or c.variables_set or c.condition:
                            meaningful_choices += 1

        csi = round((meaningful_choices / total_choices * 100), 2) if total_choices > 0 else 100.0

        # Dialogue Reachability Coverage (DRC)
        total_words = 0
        reachable_words = 0
        if labels:
            for lname, lbl in labels.items():
                wc = getattr(lbl, "word_count", 0)
                total_words += wc
                if lname in self.reachable_nodes or f"label:{lname}" in self.reachable_nodes:
                    reachable_words += wc
        drc = round((reachable_words / total_words * 100), 2) if total_words > 0 else 100.0

        # Dead State Variable Ratio (DSVR)
        vars_written = set(variables_written or set())
        vars_read = set(variables_read or set())
        dead_vars = vars_written - vars_read
        dsvr = round((len(dead_vars) / len(vars_written) * 100), 2) if vars_written else 0.0

        # ISO 25010 Evaluation Scores
        functional_completeness = round((nrr * 0.5) + (ecr * 0.5), 2)
        penalty = (dead_ends_count * 25) + (broken_jumps_count * 30) + (len(self.unreached_endings) * 20)
        functional_correctness = max(0.0, round(100.0 - penalty, 2))

        if functional_correctness == 100.0 and functional_completeness == 100.0:
            health_grade = "A (Valid Penuh / Ideal)"
            health_color = "emerald"
        elif functional_correctness >= 75.0 and functional_completeness >= 80.0:
            health_grade = "B (Peringatan Minor)"
            health_color = "amber"
        else:
            health_grade = "C (Cacat Logika Kritis)"
            health_color = "rose"

        path_lengths = [p.shortest_path_length for p in self.ending_paths if p.is_reachable]
        path_variance = round(statistics.variance(path_lengths), 2) if len(path_lengths) > 1 else 0.0
        auto_repairs_count = sum(1 for a in self.anomalies if a.repair_patch)
        semantic_defects_count = sum(1 for a in self.anomalies if a.type in ('infeasible_path', 'dead_variable_check', 'unsatisfiable_condition'))

        return {
            "total_nodes": total_nodes,
            "total_edges": total_edges,
            "reachable_nodes": num_reachable,
            "unreachable_nodes": num_unreachable,
            "node_reachability_rate": round(nrr, 2),
            "total_endings": total_endings,
            "reached_endings": reached_endings,
            "unreached_endings": len(self.unreached_endings),
            "ending_coverage_rate": round(ecr, 2),
            "dead_ends_count": dead_ends_count,
            "broken_jumps_count": broken_jumps_count,
            "semantic_defects_count": semantic_defects_count,
            "auto_repairs_count": auto_repairs_count,
            "path_length_variance": path_variance,
            "cyclomatic_complexity": cyclomatic_complexity,
            "cyclomatic_density": cyclomatic_density,
            "choice_significance_index": csi,
            "total_choices": total_choices,
            "meaningful_choices": meaningful_choices,
            "dialogue_reachability_coverage": drc,
            "total_dialogue_words": total_words,
            "reachable_dialogue_words": reachable_words,
            "dead_state_variable_ratio": dsvr,
            "dead_variables": list(dead_vars),
            "functional_completeness": functional_completeness,
            "functional_correctness": functional_correctness,
            "health_grade": health_grade,
            "health_color": health_color
        }

    def _export_vis_graph(self) -> Dict[str, Any]:
        """
        Exports graph nodes and edges styled for vis-network.js.
        Color coding:
        - Start: #2563eb (Blue)
        - Scene: #475569 (Slate)
        - Menu: #9333ea (Purple)
        - Choice: #0284c7 (Sky)
        - Good Ending: #16a34a (Green)
        - Bad Ending: #dc2626 (Red/Dark)
        - Neutral/Normal Ending: #059669 (Emerald)
        - Dead-End: #ef4444 (Bright Red with border)
        - Unreachable: #f97316 (Orange/Dashed border)
        - Broken Jump: #b91c1c (Dark Crimson Alert)
        """
        vis_nodes = []
        vis_edges = []

        for node_id, data in self.graph.nodes(data=True):
            node_type = data.get("node_type", "scene")
            is_reach = node_id in self.reachable_nodes
            is_dead_end = node_id in self.dead_end_nodes
            is_broken = node_id in self.broken_jump_nodes
            is_ending = data.get("is_ending", False) or node_id in self.ending_nodes

            # Light Theme Node Styles
            bg_color = "#f8fafc"
            border_color = "#94a3b8"
            shape = "box"
            border_width = 1.5
            font_color = "#0f172a"

            if node_id == self.start_node or node_type == "start":
                bg_color = "#2563eb"
                border_color = "#1d4ed8"
                shape = "ellipse"
                border_width = 2
                font_color = "#ffffff"
            elif is_broken:
                bg_color = "#fef2f2"
                border_color = "#dc2626"
                border_width = 2
                shape = "box"
                font_color = "#991b1b"
            elif is_dead_end:
                bg_color = "#fee2e2"
                border_color = "#b91c1c"
                border_width = 2.5
                shape = "box"
                font_color = "#7f1d1d"
            elif is_ending:
                etype = data.get("ending_type", "normal")
                if etype in ["good", "true"]:
                    bg_color = "#dcfce7"
                    border_color = "#16a34a"
                    font_color = "#14532d"
                elif etype == "bad":
                    bg_color = "#fee2e2"
                    border_color = "#ef4444"
                    font_color = "#7f1d1d"
                else:
                    bg_color = "#ecfdf5"
                    border_color = "#10b981"
                    font_color = "#064e3b"
                shape = "diamond"
                border_width = 2
            elif node_type == "menu":
                bg_color = "#f3e8ff"
                border_color = "#a855f7"
                shape = "hexagon"
                font_color = "#581c87"
                border_width = 1.5
            elif node_type == "choice":
                bg_color = "#f0f9ff"
                border_color = "#0ea5e9"
                shape = "box"
                font_color = "#0369a1"
                border_width = 1.5
            elif node_type == "condition":
                bg_color = "#fef3c7"
                border_color = "#f59e0b"
                shape = "hexagon"
                font_color = "#92400e"
                border_width = 1.5

            # Modify border if unreachable
            if not is_reach and node_id != self.start_node:
                bg_color = "#fff7ed"
                border_color = "#f97316"
                font_color = "#9a3412"
                border_width = 2

            vis_nodes.append({
                "id": node_id,
                "label": data.get("label", node_id),
                "title": f"<b>{data.get('name', node_id)}</b><br>Tipe: {node_type}<br>File: {data.get('file', '-')}:{data.get('line', 0)}<br>Reachable: {'Ya' if is_reach else 'TIDAK'}<br>Preview: {data.get('dialogue', '-')}",
                "color": {
                    "background": bg_color,
                    "border": border_color,
                    "highlight": {"background": "#e0e7ff", "border": "#4338ca"}
                },
                "borderWidth": border_width,
                "shape": shape,
                "font": {"color": font_color, "size": 13, "face": "Inter, sans-serif"},
                "margin": 9,
                "details": {
                    "name": data.get("name", node_id),
                    "type": node_type,
                    "file": data.get("file", "-"),
                    "line": data.get("line", 0),
                    "is_reachable": is_reach,
                    "is_dead_end": is_dead_end,
                    "is_ending": is_ending,
                    "dialogue": data.get("dialogue", ""),
                    "variables": data.get("variables", []),
                    "code_snippet": data.get("code_snippet", "")
                }
            })

        for u, v, edata in self.graph.edges(data=True):
            edge_type = edata.get("type", "sequential")
            edge_label = edata.get("label", "")
            is_broken = edata.get("type") == "broken_jump"

            edge_color = "#64748b"
            width = 1.5
            dashes = False

            if edge_type == "choice_branch":
                edge_color = "#0284c7"
                width = 1.8
            elif edge_type == "jump":
                edge_color = "#6366f1"
                width = 1.8
            elif is_broken:
                edge_color = "#dc2626"
                width = 2.5
                dashes = True

            vis_edges.append({
                "from": u,
                "to": v,
                "label": edge_label if len(edge_label) <= 25 else edge_label[:22] + "...",
                "title": f"Transisi: {edge_label}<br>Kondisi: {edata.get('condition', '-')}",
                "arrows": "to",
                "color": {"color": edge_color, "highlight": "#2563eb"},
                "width": width,
                "dashes": dashes,
                "font": {"color": "#334155", "size": 11, "align": "middle", "strokeWidth": 3, "strokeColor": "#ffffff"}
            })

        return {
            "nodes": vis_nodes,
            "edges": vis_edges
        }

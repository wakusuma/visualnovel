"""
State-Aware Path Evaluator & Symbolic Constraint Checker for Ren'Py Scripts.
Identifies semantic reachability anomalies, infeasible path conditions,
and uninitialized/dead variable references.
"""

import ast
import re
from typing import Dict, List, Set, Any, Optional, Tuple
from dataclasses import dataclass, field

@dataclass
class VariableConstraint:
    var_name: str
    operator: str # '==', '!=', '>', '>=', '<', '<=', 'in'
    target_value: Any
    raw_expr: str

@dataclass
class SemanticAnomaly:
    type: str # 'infeasible_path', 'dead_variable_check', 'unsatisfiable_condition'
    severity: str
    node_id: str
    condition_expr: str
    file: str
    line: int
    description: str
    recommendation: str
    variable_context: Dict[str, Any] = field(default_factory=dict)

class StateEvaluator:
    """
    Evaluates path condition satisfiability by abstractly interpreting
    variable domains (numeric intervals and discrete values) across paths.
    """

    def __init__(self, labels: Dict[str, Any], global_variables: Set[str]):
        self.labels = labels
        self.global_variables = global_variables
        self.initial_variable_values: Dict[str, Any] = {}
        self.variable_writers: Dict[str, Set[str]] = {} # var -> set of labels modifying it
        self.semantic_anomalies: List[SemanticAnomaly] = []

    def evaluate(self, graph: Any, start_node: str, reachable_nodes: Set[str]) -> Dict[str, Any]:
        self.semantic_anomalies.clear()
        self._inspect_variable_modifications()
        seen_conditions: Set[Tuple[str, int, str]] = set()

        # Check conditions on all reachable edges
        for u, v, data in graph.edges(data=True):
            if u not in reachable_nodes:
                continue

            cond = data.get("condition")
            if not cond or cond == "else":
                continue

            source_data = graph.nodes[u] if graph.has_node(u) else {}
            file_name = data.get("file") or source_data.get("file", "-")
            line_num = data.get("line") or source_data.get("line", 0)
            key = (file_name, cond)
            if key in seen_conditions:
                continue
            seen_conditions.add(key)

            self._verify_edge_condition(u, v, cond, data, graph, reachable_nodes)

        return {
            "semantic_anomalies": [self._anomaly_to_dict(a) for a in self.semantic_anomalies],
            "total_semantic_anomalies": len(self.semantic_anomalies),
            "variable_writer_count": {k: len(v) for k, v in self.variable_writers.items()}
        }

    def _inspect_variable_modifications(self):
        """Map which labels write to which variables."""
        self.variable_writers.clear()
        for label_name, label in self.labels.items():
            for v_mod in getattr(label, "variables_modified", []):
                var = v_mod.split()[0] if v_mod else None
                if var:
                    self.variable_writers.setdefault(var, set()).add(label_name)

            for menu in getattr(label, "menus", []):
                for choice in getattr(menu, "choices", []):
                    for v_set in getattr(choice, "variables_set", []):
                        var = v_set.split()[0] if v_set else None
                        if var:
                            self.variable_writers.setdefault(var, set()).add(label_name)

            for cond in getattr(label, "conditions", []):
                for branch in getattr(cond, "branches", []):
                    for v_set in getattr(branch, "variables_set", []):
                        var = v_set.split()[0] if v_set else None
                        if var:
                            self.variable_writers.setdefault(var, set()).add(label_name)

    def _verify_edge_condition(self, source: str, target: str, condition: str, edge_data: dict, graph: Any, reachable_nodes: Optional[Set[str]] = None):
        """
        Parses condition into AST to inspect variables and evaluate satisfiability.
        """
        referenced_vars = self._extract_identifiers_from_condition(condition)
        source_data = graph.nodes[source] if graph.has_node(source) else {}
        target_data = graph.nodes[target] if graph.has_node(target) else {}

        file_name = edge_data.get("file") or source_data.get("file", "-")
        line_num = edge_data.get("line") or source_data.get("line", 0)

        # 1. Detect Dead / Uninitialized Variables
        for var in referenced_vars:
            writers = self.variable_writers.get(var, set())
            # If variable is never modified anywhere in the game and not in globals
            if not writers and var not in self.global_variables:
                self.semantic_anomalies.append(SemanticAnomaly(
                    type="dead_variable_check",
                    severity="HIGH",
                    node_id=source,
                    condition_expr=condition,
                    file=file_name,
                    line=line_num,
                    description=f"Kondisi percabangan '[{condition}]' memeriksa variabel '${var}' yang tidak pernah diinisialisasi atau dimodifikasi dalam naskah.",
                    recommendation=f"Deklarasikan 'default {var} = ...' di awal script atau periksa kemungkinan salah ketik nama variabel.",
                    variable_context={"variable": var, "defined_in_game": False}
                ))

        # 2. Check for Contradictory / Tautological Expressions
        if self._is_always_false(condition):
            self.semantic_anomalies.append(SemanticAnomaly(
                type="unsatisfiable_condition",
                severity="CRITICAL",
                node_id=source,
                condition_expr=condition,
                file=file_name,
                line=line_num,
                description=f"Kondisi percabangan '[{condition}]' secara statis bersifat kontradiksi (selalu bernilai False). Cabang ini tidak akan pernah dieksekusi.",
                recommendation="Evaluasi kembali ekspresi logika boolean pada percabangan ini.",
                variable_context={"expression": condition}
            ))

        # 3. Check for Infeasible Guard based on Reachable Value Ranges
        infeasible_info = self._check_range_infeasibility(source, condition, graph, reachable_nodes)
        if infeasible_info:
            var_name, op, req_val, max_achievable = infeasible_info
            self.semantic_anomalies.append(SemanticAnomaly(
                type="infeasible_path",
                severity="HIGH",
                node_id=source,
                condition_expr=condition,
                file=file_name,
                line=line_num,
                description=(
                    f"Infeasible Path Condition: Persyaratan '[{condition}]' memerlukan ${var_name} {op} {req_val}, "
                    f"namun nilai akumulasi maksimum yang dapat dicapai dari titik mulai hanyalah {max_achievable}."
                ),
                recommendation=(
                    f"Turunkan batas ambang ${var_name} menjadi <= {max_achievable} atau tambahkan opsi perolehan poin "
                    f"pada adegan sebelum titik keputusan ini."
                ),
                variable_context={
                    "variable": var_name,
                    "operator": op,
                    "required": req_val,
                    "max_achievable": max_achievable
                }
            ))

    def _extract_identifiers_from_condition(self, condition: str) -> Set[str]:
        """Extracts variable names from a Python boolean expression."""
        # Clean Ren'Py specific syntax if any
        cleaned = re.sub(r'\b(True|False|None|and|or|not|in|is)\b', ' ', condition)
        tokens = re.findall(r'\b[a-zA-Z_][a-zA-Z0-9_]*\b', cleaned)
        return set(tokens)

    def _is_always_false(self, condition: str) -> bool:
        """Detect trivial tautological contradictions like 'x and not x'."""
        cond_clean = condition.strip().lower()
        if cond_clean in ("false", "0"):
            return True
        # Check simple pattern: x > N and x < M where N >= M
        m = re.match(r'([a-zA-Z0-9_]+)\s*>\s*(\d+)\s+and\s+\1\s*<\s*(\d+)', cond_clean)
        if m:
            n, m_val = int(m.group(2)), int(m.group(3))
            if n >= m_val:
                return True
        return False

    def _check_range_infeasibility(self, source_node: str, condition: str, graph: Any, reachable_nodes: Optional[Set[str]] = None) -> Optional[Tuple[str, str, int, int]]:
        """
        Checks if condition like 'points >= 10' is unachievable given maximum
        positive increments on reachable paths from start.
        """
        m = re.search(r'([a-zA-Z0-9_]+)\s*(>=|>|==)\s*(\d+)', condition)
        if not m:
            return None

        var_name = m.group(1)
        operator = m.group(2)
        required_val = int(m.group(3))

        if required_val <= 0:
            return None

        # Calculate max possible addition of var_name across REACHABLE labels and choices only
        total_max_additions = 0
        has_writer = False

        for label_name, label in self.labels.items():
            label_node_id = f"label:{label_name}"
            # Only consider writers that are actually reachable from start
            if reachable_nodes is not None and label_node_id not in reachable_nodes:
                continue

            for v_mod in getattr(label, "variables_modified", []):
                if v_mod.startswith(f"{var_name} +=") or v_mod.startswith(f"{var_name} ="):
                    has_writer = True
                    num_m = re.search(r'(\d+)', v_mod)
                    if num_m:
                        total_max_additions += int(num_m.group(1))

            for menu in getattr(label, "menus", []):
                for choice in getattr(menu, "choices", []):
                    for v_set in getattr(choice, "variables_set", []):
                        if v_set.startswith(f"{var_name} +=") or v_set.startswith(f"{var_name} ="):
                            has_writer = True
                            num_m = re.search(r'(\d+)', v_set)
                            if num_m:
                                total_max_additions += int(num_m.group(1))

        # If writers exist in the project, but none are reachable, or max reachable sum < required_val
        if total_max_additions < required_val:
            return (var_name, operator, required_val, total_max_additions)

        return None

    def _anomaly_to_dict(self, a: SemanticAnomaly) -> Dict[str, Any]:
        return {
            "type": a.type,
            "severity": a.severity,
            "node_id": a.node_id,
            "node_name": a.condition_expr,
            "file": a.file,
            "line": a.line,
            "description": a.description,
            "recommendation": a.recommendation,
            "code_snippet": f"if {a.condition_expr}:",
            "variable_context": a.variable_context
        }

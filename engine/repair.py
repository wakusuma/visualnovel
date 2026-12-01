"""
Automated Narrative Repair (APR) Engine & Witness Path Generator for Ren'Py Scripts.
Synthesizes concrete patch proposals for broken jumps, dead-ends, and infeasible conditions,
and computes minimal decision breadcrumb paths to reproduce anomalies.
"""

import difflib
import networkx as nx
from typing import Dict, List, Set, Any, Optional, Tuple
from dataclasses import dataclass, field

@dataclass
class RepairPatch:
    anomaly_type: str
    target_node: str
    file: str
    line: int
    title: str
    explanation: str
    suggested_fix: str
    diff_patch: str
    confidence: float # 0.0 - 1.0
    action_type: str # 'REPLACE_TARGET', 'INSERT_TERMINATION', 'ADJUST_THRESHOLD'

@dataclass
class WitnessPath:
    target_node: str
    steps_count: int
    path_nodes: List[str]
    player_actions: List[str]
    reproduction_guide: str

class NarrativeRepairEngine:
    """
    Automated Program Repair (APR) engine customized for interactive narrative scripts.
    Generates unified diff patches and counterexample witness paths.
    """

    def __init__(self, all_labels: Set[str], graph: Optional[nx.DiGraph] = None):
        self.all_labels = set(all_labels)
        self.graph = graph

    def repair_broken_jump(self, target_name: str, file: str, line: int, code_snippet: str = "") -> Optional[RepairPatch]:
        """
        Synthesizes patch for broken jump targets using Levenshtein / SequenceMatcher
        against valid declared labels.
        """
        if not self.all_labels:
            return None

        # Filter out private labels
        candidates = [l for l in self.all_labels if not l.startswith("_")]
        matches = difflib.get_close_matches(target_name, candidates, n=3, cutoff=0.45)

        if not matches:
            # Fallback: substring or containment matching
            matches = [c for c in candidates if target_name in c or c in target_name]

        if not matches:
            return None

        best_match = matches[0]
        ratio = difflib.SequenceMatcher(None, target_name, best_match).ratio()
        confidence = round(ratio, 2)

        original_line = f"jump {target_name}"
        fixed_line = f"jump {best_match}"

        diff = (
            f"--- a/{file}\n"
            f"+++ b/{file}\n"
            f"@@ -{line},1 +{line},1 @@\n"
            f"-    {original_line}\n"
            f"+    {fixed_line}  # Auto-Repair (Confidence: {int(confidence*100)}%)"
        )

        return RepairPatch(
            anomaly_type="broken_jump",
            target_node=f"broken:{target_name}",
            file=file,
            line=line,
            title=f"Koreksi Typo Label: '{target_name}' -> '{best_match}'",
            explanation=f"Label '{target_name}' tidak ditemukan. Ditemukan kemiripan {int(confidence*100)}% dengan label terdefinisi '{best_match}'.",
            suggested_fix=f"Ubah 'jump {target_name}' menjadi 'jump {best_match}'",
            diff_patch=diff,
            confidence=confidence,
            action_type="REPLACE_TARGET"
        )

    def repair_dead_end(self, node_id: str, label_name: str, file: str, line: int, code_snippet: str = "") -> RepairPatch:
        """
        Synthesizes patch for dead-end (softlock) scenes by inserting explicit return.
        """
        diff = (
            f"--- a/{file}\n"
            f"+++ b/{file}\n"
            f"@@ -{line},1 +{line},2 @@\n"
            f"     {code_snippet.splitlines()[-1] if code_snippet else '# baris adegan'}\n"
            f"+    return  # Auto-Repair: Akhiri alur secara sah untuk mencegah softlock"
        )

        return RepairPatch(
            anomaly_type="dead_end",
            target_node=node_id,
            file=file,
            line=line,
            title=f"Tambahkan Terminasi Sah (return) pada '{label_name}'",
            explanation="Adegan ini tidak memiliki opsi dialog lanjutan maupun perintah perpindahan alur, memicu softlock.",
            suggested_fix="Sisipkan instruksi 'return' di akhir adegan ini.",
            diff_patch=diff,
            confidence=0.95,
            action_type="INSERT_TERMINATION"
        )

    def repair_infeasible_path(self, node_id: str, cond_expr: str, var_name: str, req_val: int, max_val: int, file: str, line: int) -> RepairPatch:
        """
        Synthesizes patch for unachievable condition guard thresholds.
        """
        new_expr = cond_expr.replace(f"{req_val}", f"{max_val}")
        diff = (
            f"--- a/{file}\n"
            f"+++ b/{file}\n"
            f"@@ -{line},1 +{line},1 @@\n"
            f"-    if {cond_expr}:\n"
            f"+    if {new_expr}:  # Auto-Repair: Sesuaikan ambang batas dengan akumulasi maks ({max_val})"
        )

        return RepairPatch(
            anomaly_type="infeasible_path",
            target_node=node_id,
            file=file,
            line=line,
            title=f"Kalibrasi Ambang Batas Variabel ${var_name} ({req_val} -> {max_val})",
            explanation=f"Persyaratan '{cond_expr}' meminta nilai {req_val}, padahal nilai maksimum yang dapat dikumpulkan pemain hanyalah {max_val}.",
            suggested_fix=f"Ubah syarat menjadi '{new_expr}' agar rute dapat dicapai pemain.",
            diff_patch=diff,
            confidence=0.88,
            action_type="ADJUST_THRESHOLD"
        )

    def generate_witness_path(self, start_node: str, target_node: str) -> Optional[WitnessPath]:
        """
        Generates the shortest sequence of player decisions to trigger or reach the anomaly.
        """
        if not self.graph or not self.graph.has_node(start_node) or not self.graph.has_node(target_node):
            return None

        try:
            nodes = nx.shortest_path(self.graph, start_node, target_node)
        except Exception:
            return None

        actions = []
        for i in range(len(nodes) - 1):
            u, v = nodes[i], nodes[i+1]
            edge_data = self.graph.get_edge_data(u, v) or {}
            edge_lbl = edge_data.get("label", "")
            node_type = self.graph.nodes[v].get("node_type", "")
            node_name = self.graph.nodes[v].get("name", v)

            if "Pilih:" in edge_lbl:
                actions.append(edge_lbl)
            elif "jump" in edge_lbl:
                actions.append(f"Alur berpindah ke '{node_name}'")
            elif node_type == "menu":
                actions.append(f"Mencapai Titik Keputusan: '{node_name}'")
            elif "broken" in v:
                actions.append(f"LOMPAT KE TARGET RUSAK: '{node_name}' (CRASH/ANOMALI)")

        guide_text = " -> ".join(actions) if actions else "Jalur langsung dari simpul awal."

        return WitnessPath(
            target_node=target_node,
            steps_count=len(nodes),
            path_nodes=nodes,
            player_actions=actions,
            reproduction_guide=guide_text
        )

    def apply_repairs(self, scripts: Dict[str, str], anomalies: List[Any]) -> Tuple[Dict[str, str], int, List[str]]:
        """
        Executes Automated Program Repair (APR) directly onto script file contents.
        Applies concrete syntax mutations for broken jumps, dead-ends, and guard conditions.
        Returns: (repaired_scripts_dict, count_of_repairs_applied, log_messages)
        """
        import re
        repaired = {k: v for k, v in scripts.items()}
        applied_count = 0
        logs = []

        for a in anomalies:
            # Support both dictionary and dataclass
            a_type = getattr(a, "type", None) or (a.get("type") if isinstance(a, dict) else "")
            a_file = getattr(a, "file", None) or (a.get("file") if isinstance(a, dict) else "")
            a_line = getattr(a, "line", 0) or (a.get("line", 0) if isinstance(a, dict) else 0)
            a_node_id = getattr(a, "node_id", "") or (a.get("node_id", "") if isinstance(a, dict) else "")
            a_node_name = getattr(a, "node_name", "") or (a.get("node_name", "") if isinstance(a, dict) else "")

            if not a_file or a_file not in repaired:
                continue

            content = repaired[a_file]
            lines = content.splitlines(keepends=True)

            # 1. Broken Jump Repair
            if a_type == "broken_jump":
                target_name = a_node_name.replace("ERROR: ", "").strip()
                if not target_name and "broken:" in a_node_id:
                    target_name = a_node_id.replace("broken:", "").strip()

                patch = self.repair_broken_jump(target_name, a_file, a_line)
                if patch and patch.suggested_fix:
                    m = re.search(r"menjadi 'jump\s+([a-zA-Z0-9_]+)'", patch.suggested_fix)
                    best_match = m.group(1) if m else None

                    if best_match:
                        idx = max(0, a_line - 1)
                        replaced = False
                        if idx < len(lines) and re.search(rf'\bjump\s+{re.escape(target_name)}\b', lines[idx]):
                            lines[idx] = re.sub(rf'\bjump\s+{re.escape(target_name)}\b', f'jump {best_match}', lines[idx])
                            replaced = True
                        else:
                            for i, l in enumerate(lines):
                                if re.search(rf'\bjump\s+{re.escape(target_name)}\b', l):
                                    lines[i] = re.sub(rf'\bjump\s+{re.escape(target_name)}\b', f'jump {best_match}', l)
                                    replaced = True
                                    break
                        if replaced:
                            applied_count += 1
                            logs.append(f"[{a_file}] Memperbaiki typo jump: '{target_name}' -> '{best_match}'")
                            repaired[a_file] = "".join(lines)

            # 2. Dead-End (Softlock) Repair: Insert Return
            elif a_type == "dead_end":
                clean_lbl = a_node_name.replace("label:", "").strip()
                lbl_start_idx = -1
                for i, l in enumerate(lines):
                    if re.match(rf'^\s*label\s+{re.escape(clean_lbl)}\b', l):
                        lbl_start_idx = i
                        break

                if lbl_start_idx != -1:
                    end_idx = len(lines)
                    for j in range(lbl_start_idx + 1, len(lines)):
                        if re.match(r'^\s*label\s+[a-zA-Z0-9_]+', lines[j]) or (lines[j].strip() and not lines[j].startswith(" ") and not lines[j].startswith("#")):
                            end_idx = j
                            break

                    indent = "    "
                    for k in range(end_idx - 1, lbl_start_idx, -1):
                        if lines[k].strip():
                            indent = re.match(r'^\s*', lines[k]).group(0) or "    "
                            break

                    lines.insert(end_idx, f"{indent}return  # Auto-Repair: Terminasi sah pencegah softlock\n")
                    applied_count += 1
                    logs.append(f"[{a_file}] Menyisipkan instruksi 'return' pada akhir label '{clean_lbl}' (Pencegahan Softlock)")
                    repaired[a_file] = "".join(lines)

            # 3. Infeasible Path Repair (interval-bounded threshold recalibration: k' = lambda_max)
            elif a_type == "infeasible_path":
                cond_target = a_node_name.strip()
                a_sfix = getattr(a, "suggested_fix", "") or (a.get("suggested_fix", "") if isinstance(a, dict) else "")
                # Extract exact interval upper-bound recalibrated expression if provided by repair_infeasible_path
                m_fix = re.search(r"menjadi '([^']+)'", a_sfix)
                replacement_expr = m_fix.group(1).strip() if m_fix else None

                patched = False
                for i, l in enumerate(lines):
                    if cond_target in l:
                        if replacement_expr:
                            lines[i] = l.replace(cond_target, replacement_expr)
                            patched = True
                            break
                        elif ">=" in cond_target:
                            v_part = cond_target.split(">=")[0].strip()
                            lines[i] = l.replace(cond_target, f"{v_part} >= 0")
                            patched = True
                            break
                        elif ">" in cond_target:
                            v_part = cond_target.split(">")[0].strip()
                            lines[i] = l.replace(cond_target, f"{v_part} >= 0")
                            patched = True
                            break

                if not patched:
                    idx = max(0, a_line - 1)
                    target_val = "0"
                    if replacement_expr:
                        m_num = re.search(r"[><=]+\s*(-?\d+)", replacement_expr)
                        if m_num:
                            target_val = m_num.group(1)
                    for target_idx in range(max(0, idx - 2), min(len(lines), idx + 15)):
                        line_str = lines[target_idx]
                        if "if " in line_str and re.search(r'[><=]+\s*\d+', line_str):
                            lines[target_idx] = re.sub(r'>=\s*\d+', f'>= {target_val}', line_str)
                            patched = True
                            break

                if patched:
                    applied_count += 1
                    logs.append(f"[{a_file}] Mengkalibrasi ambang batas guard kondisi '{cond_target}' -> '{replacement_expr or (cond_target + ' (>= 0)')}' agar alur dapat dicapai pemain")
                    repaired[a_file] = "".join(lines)

        return repaired, applied_count, logs

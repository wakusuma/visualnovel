import re
from typing import Dict, List, Optional, Tuple, Set
from dataclasses import dataclass, field

@dataclass
class ChoiceNode:
    id: str
    text: str
    condition: Optional[str]
    line: int
    target_jump: Optional[str] = None
    target_call: Optional[str] = None
    is_return: bool = False
    variables_set: List[str] = field(default_factory=list)
    code_snippet: str = ""

@dataclass
class MenuNode:
    id: str
    label_name: str
    file: str
    line: int
    caption: str
    choices: List[ChoiceNode] = field(default_factory=list)
    code_snippet: str = ""

@dataclass
class ConditionBranch:
    condition: str
    line: int
    target_jump: Optional[str] = None
    target_call: Optional[str] = None
    is_return: bool = False
    variables_set: List[str] = field(default_factory=list)

@dataclass
class ConditionNode:
    id: str
    label_name: str
    file: str
    line: int
    branches: List[ConditionBranch] = field(default_factory=list)

@dataclass
class StoryLabel:
    name: str
    file: str
    line: int
    params: str = ""
    dialogue_preview: str = ""
    word_count: int = 0
    menus: List[MenuNode] = field(default_factory=list)
    conditions: List[ConditionNode] = field(default_factory=list)
    direct_jumps: List[Tuple[str, int, str]] = field(default_factory=list) # (target, line, condition)
    direct_calls: List[Tuple[str, int, str]] = field(default_factory=list) # (target, line, condition)
    has_return: bool = False
    return_line: Optional[int] = None
    is_ending: bool = False
    ending_type: str = "normal" # 'good', 'bad', 'true', 'neutral', 'normal'
    variables_modified: List[str] = field(default_factory=list)
    code_lines: List[str] = field(default_factory=list)

class RenPyParser:
    """
    Parser for Ren'Py visual novel scripts (.rpy).
    Extracts labels, menus, choices, conditional jumps, calls, returns, and variables.
    """

    LABEL_REGEX = re.compile(r'^\s*label\s+([a-zA-Z0-9_]+)(\s*\([^)]*\))?\s*:\s*(#.*)?$')
    JUMP_REGEX = re.compile(r'^\s*jump\s+([a-zA-Z0-9_]+)\s*(#.*)?$')
    CALL_REGEX = re.compile(r'^\s*call\s+([a-zA-Z0-9_]+)(\s+from\s+[a-zA-Z0-9_]+)?\s*(#.*)?$')
    RETURN_REGEX = re.compile(r'^\s*return(\s+.*)?\s*(#.*)?$')
    MENU_REGEX = re.compile(r'^\s*menu(\s+[a-zA-Z0-9_]+)?\s*:\s*(#.*)?$')
    IF_REGEX = re.compile(r'^\s*if\s+(.+?)\s*:\s*(#.*)?$')
    ELIF_REGEX = re.compile(r'^\s*elif\s+(.+?)\s*:\s*(#.*)?$')
    ELSE_REGEX = re.compile(r'^\s*else\s*:\s*(#.*)?$')
    VAR_REGEX = re.compile(r'^\s*\$\s*([a-zA-Z0-9_]+)\s*(\+=|-=|=)\s*(.+)$')
    DEFAULT_VAR_REGEX = re.compile(r'^\s*default\s+([a-zA-Z0-9_]+)\s*=\s*(.+)$')
    CHOICE_REGEX = re.compile(r'^\s*"([^"\\]*(?:\\.[^"\\]*)*)"(\s+if\s+(.+?))?\s*:\s*(#.*)?$')

    def __init__(self):
        self.labels: Dict[str, StoryLabel] = {}
        self.all_label_names: Set[str] = set()
        self.global_variables: Set[str] = set()
        self.variables_written: Set[str] = set()
        self.variables_read: Set[str] = set()
        self.total_choices: int = 0
        self.meaningful_choices: int = 0
        self.files_parsed: List[str] = []

    def parse_scripts(self, script_files: Dict[str, str]) -> Dict[str, StoryLabel]:
        """
        Parses all script files in the project.
        script_files: { "script.rpy": "content...", "ch1.rpy": "content..." }
        """
        self.labels.clear()
        self.all_label_names.clear()
        self.global_variables.clear()
        self.variables_written.clear()
        self.variables_read.clear()
        self.total_choices = 0
        self.meaningful_choices = 0
        self.files_parsed = list(script_files.keys())

        # First pass: find global variables and all label names
        for filename, content in script_files.items():
            lines = content.splitlines()
            for line in lines:
                def_m = self.DEFAULT_VAR_REGEX.match(line)
                if def_m:
                    v_name = def_m.group(1)
                    self.global_variables.add(v_name)
                    self.variables_written.add(v_name)

                lbl_m = self.LABEL_REGEX.match(line)
                if lbl_m:
                    l_name = lbl_m.group(1)
                    if not l_name.startswith("_"):
                        self.all_label_names.add(l_name)

        # Second pass: parse each file into structured labels
        for filename, content in script_files.items():
            self._parse_file(filename, content)

        # Third pass: compute total choices & meaningful choice metrics
        total_c = 0
        meaningful_c = 0
        for lbl in self.labels.values():
            for menu in lbl.menus:
                for c in menu.choices:
                    total_c += 1
                    if c.target_jump or c.target_call or c.is_return or c.variables_set or c.condition:
                        meaningful_c += 1
        self.total_choices = total_c
        self.meaningful_choices = meaningful_c

        return self.labels

    def _parse_file(self, filename: str, content: str):
        lines = content.splitlines()
        total_lines = len(lines)
        i = 0

        current_label: Optional[StoryLabel] = None

        while i < total_lines:
            line = lines[i]
            stripped = line.strip()

            if not stripped or stripped.startswith("#"):
                i += 1
                continue

            lbl_m = self.LABEL_REGEX.match(line)
            if lbl_m:
                label_name = lbl_m.group(1)
                # Ignore private Ren'Py internal engine labels
                if label_name.startswith("_"):
                    i += 1
                    continue

                params = lbl_m.group(2) or ""

                # Save previous label if exists
                if current_label:
                    self._finalize_label(current_label)

                current_label = StoryLabel(
                    name=label_name,
                    file=filename,
                    line=i + 1,
                    params=params.strip()
                )
                self.labels[label_name] = current_label
                i += 1
                continue

            if current_label is None:
                # Top level code outside label
                i += 1
                continue

            current_label.code_lines.append(line)

            # Check variable assignment
            var_m = self.VAR_REGEX.match(line)
            if var_m:
                var_name = var_m.group(1)
                self.global_variables.add(var_name)
                self.variables_written.add(var_name)
                current_label.variables_modified.append(f"{var_name} {var_m.group(2)} {var_m.group(3).strip()}")
                i += 1
                continue

            # Dialogue word count & preview
            dia_m = re.match(r'^\s*(?:[a-zA-Z0-9_]+\s+)?"([^"\\]*(?:\\.[^"\\]*)*)"', line)
            if dia_m:
                raw_text = dia_m.group(1)
                current_label.word_count += len(raw_text.split())
                if not current_label.dialogue_preview:
                    clean_dia = line.strip()
                    if len(clean_dia) > 80:
                        clean_dia = clean_dia[:77] + "..."
                    current_label.dialogue_preview = clean_dia
            elif not current_label.dialogue_preview and (line.strip().startswith('"') or re.match(r'^\s*[a-zA-Z0-9_]+\s+"', line)):
                clean_dia = line.strip()
                if len(clean_dia) > 80:
                    clean_dia = clean_dia[:77] + "..."
                current_label.dialogue_preview = clean_dia

            # Check Menu
            menu_m = self.MENU_REGEX.match(line)
            if menu_m:
                menu_node, next_i = self._parse_menu(current_label.name, filename, lines, i)
                current_label.menus.append(menu_node)
                i = next_i
                continue

            # Check Conditional If
            if_m = self.IF_REGEX.match(line)
            if if_m:
                cond_node, next_i = self._parse_conditions(current_label.name, filename, lines, i)
                if cond_node:
                    current_label.conditions.append(cond_node)
                i = next_i
                continue

            # Check direct Jump
            jump_m = self.JUMP_REGEX.match(line)
            if jump_m:
                target = jump_m.group(1)
                current_label.direct_jumps.append((target, i + 1, ""))
                i += 1
                continue

            # Check direct Call
            call_m = self.CALL_REGEX.match(line)
            if call_m:
                target = call_m.group(1)
                current_label.direct_calls.append((target, i + 1, ""))
                i += 1
                continue

            # Check Return
            ret_m = self.RETURN_REGEX.match(line)
            if ret_m:
                current_label.has_return = True
                current_label.return_line = i + 1
                i += 1
                continue

            i += 1

        if current_label:
            self._finalize_label(current_label)

    def _parse_menu(self, label_name: str, filename: str, lines: List[str], start_idx: int) -> Tuple[MenuNode, int]:
        menu_line = lines[start_idx]
        base_indent = len(menu_line) - len(menu_line.lstrip())
        menu_id = f"menu_{label_name}_L{start_idx + 1}"

        menu = MenuNode(
            id=menu_id,
            label_name=label_name,
            file=filename,
            line=start_idx + 1,
            caption=""
        )

        i = start_idx + 1
        current_choice: Optional[ChoiceNode] = None
        choice_idx = 0

        while i < len(lines):
            line = lines[i]
            if not line.strip() or line.strip().startswith("#"):
                i += 1
                continue

            indent = len(line) - len(line.lstrip())
            if indent <= base_indent:
                # End of menu block
                break

            # Check if this line is a choice option
            choice_m = self.CHOICE_REGEX.match(line)
            if choice_m:
                choice_text = choice_m.group(1)
                choice_cond = choice_m.group(3)
                choice_idx += 1
                choice_id = f"{menu_id}_c{choice_idx}"

                if choice_cond:
                    tokens = re.findall(r'\b([a-zA-Z_][a-zA-Z0-9_]*)\b', choice_cond)
                    for t in tokens:
                        self.variables_read.add(t)

                current_choice = ChoiceNode(
                    id=choice_id,
                    text=choice_text,
                    condition=choice_cond.strip() if choice_cond else None,
                    line=i + 1,
                    code_snippet=line.strip()
                )
                menu.choices.append(current_choice)
                i += 1
                continue

            # If not a choice header, could be menu caption (string before choices)
            if not menu.choices and line.strip().startswith('"') and not line.strip().endswith(':'):
                menu.caption = line.strip().strip('"')
                i += 1
                continue

            # Inside a choice block
            if current_choice:
                jump_m = self.JUMP_REGEX.match(line)
                if jump_m:
                    current_choice.target_jump = jump_m.group(1)

                call_m = self.CALL_REGEX.match(line)
                if call_m:
                    current_choice.target_call = call_m.group(1)

                ret_m = self.RETURN_REGEX.match(line)
                if ret_m:
                    current_choice.is_return = True

                var_m = self.VAR_REGEX.match(line)
                if var_m:
                    var_name = var_m.group(1)
                    self.global_variables.add(var_name)
                    self.variables_written.add(var_name)
                    current_choice.variables_set.append(f"{var_name} {var_m.group(2)} {var_m.group(3).strip()}")

            i += 1

        return menu, i

    def _parse_conditions(self, label_name: str, filename: str, lines: List[str], start_idx: int) -> Tuple[ConditionNode, int]:
        first_line = lines[start_idx]
        base_indent = len(first_line) - len(first_line.lstrip())
        cond_id = f"cond_{label_name}_L{start_idx + 1}"

        cond_node = ConditionNode(
            id=cond_id,
            label_name=label_name,
            file=filename,
            line=start_idx + 1
        )

        i = start_idx
        current_branch: Optional[ConditionBranch] = None

        while i < len(lines):
            line = lines[i]
            if not line.strip() or line.strip().startswith("#"):
                i += 1
                continue

            indent = len(line) - len(line.lstrip())

            # Check if/elif/else at the same base indentation
            if indent == base_indent:
                if_m = self.IF_REGEX.match(line)
                elif_m = self.ELIF_REGEX.match(line)
                else_m = self.ELSE_REGEX.match(line)

                if if_m:
                    cond_expr = if_m.group(1).strip()
                    for t in re.findall(r'\b([a-zA-Z_][a-zA-Z0-9_]*)\b', cond_expr):
                        self.variables_read.add(t)
                    current_branch = ConditionBranch(condition=cond_expr, line=i + 1)
                    cond_node.branches.append(current_branch)
                    i += 1
                    continue
                elif elif_m:
                    cond_expr = elif_m.group(1).strip()
                    for t in re.findall(r'\b([a-zA-Z_][a-zA-Z0-9_]*)\b', cond_expr):
                        self.variables_read.add(t)
                    current_branch = ConditionBranch(condition=cond_expr, line=i + 1)
                    cond_node.branches.append(current_branch)
                    i += 1
                    continue
                elif else_m:
                    current_branch = ConditionBranch(condition="else", line=i + 1)
                    cond_node.branches.append(current_branch)
                    i += 1
                    continue
                else:
                    # Statement at same indentation that is not elif/else -> block ends
                    break
            elif indent < base_indent:
                # Dedented -> condition block finished
                break

            # Inside condition branch
            if current_branch:
                jump_m = self.JUMP_REGEX.match(line)
                if jump_m:
                    current_branch.target_jump = jump_m.group(1)

                call_m = self.CALL_REGEX.match(line)
                if call_m:
                    current_branch.target_call = call_m.group(1)

                ret_m = self.RETURN_REGEX.match(line)
                if ret_m:
                    current_branch.is_return = True

                var_m = self.VAR_REGEX.match(line)
                if var_m:
                    var_name = var_m.group(1)
                    self.global_variables.add(var_name)
                    self.variables_written.add(var_name)
                    current_branch.variables_set.append(f"{var_name} {var_m.group(2)} {var_m.group(3).strip()}")

            i += 1

        # Only keep condition blocks that actually alter story control flow (have jump, call, or return)
        has_flow_control = any(
            b.target_jump or b.target_call or b.is_return for b in cond_node.branches
        )
        if not has_flow_control:
            # Inline dialog variation, not a narrative control flow branch
            return None, i

        return cond_node, i

    def _finalize_label(self, label: StoryLabel):
        """
        Classifies whether the label represents an ending based on name, return statements, and content.
        """
        name_lower = label.name.lower()
        ending_keywords = ['ending', 'end_', '_end', 'epilogue', 'gameover', 'game_over', 'fin', 'tamat', 'kalah', 'menang']

        is_named_ending = any(kw in name_lower for kw in ending_keywords)

        if is_named_ending or (label.has_return and not label.direct_jumps and not label.menus):
            label.is_ending = True
            if any(k in name_lower for k in ['good', 'true', 'happy', 'best', 'marry', 'win', 'success']):
                label.ending_type = 'good'
            elif any(k in name_lower for k in ['bad', 'dead', 'death', 'fail', 'loss', 'gameover', 'tragic', 'worst']):
                label.ending_type = 'bad'
            elif any(k in name_lower for k in ['true', 'secret', 'special']):
                label.ending_type = 'true'
            elif any(k in name_lower for k in ['neutral', 'normal']):
                label.ending_type = 'neutral'
            else:
                label.ending_type = 'normal'

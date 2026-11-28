import networkx as nx
from typing import Dict, List, Tuple, Any, Optional
from engine.parser import StoryLabel, ChoiceNode, MenuNode, ConditionNode

class GraphBuilder:
    """
    Builds a NetworkX DiGraph representing the visual novel story structure.
    Nodes represent Scenes/Labels, Decision Menus, or Endings.
    Edges represent choices, jumps, calls, or transitions.
    """

    def __init__(self):
        self.graph = nx.DiGraph()

    def build_graph(self, labels: Dict[str, StoryLabel], all_label_names: set) -> nx.DiGraph:
        self.graph.clear()

        # Step 1: Add all labels as nodes
        for name, label in labels.items():
            node_id = f"label:{name}"
            node_type = "scene"

            if name == "start":
                node_type = "start"
            elif label.is_ending:
                node_type = f"ending_{label.ending_type}"

            self.graph.add_node(
                node_id,
                name=name,
                label=f"Label: {name}",
                node_type=node_type,
                file=label.file,
                line=label.line,
                is_ending=label.is_ending,
                ending_type=label.ending_type if label.is_ending else None,
                dialogue=label.dialogue_preview,
                variables=label.variables_modified,
                code_snippet="\n".join(label.code_lines[:15]) if label.code_lines else f"label {name}:"
            )

        # Step 2: Add Edges and intermediate nodes (Menus, Choices, Jumps)
        for name, label in labels.items():
            source_node = f"label:{name}"

            # 2.1 Menus and Choices
            for menu in label.menus:
                menu_node_id = f"menu:{menu.id}"
                self.graph.add_node(
                    menu_node_id,
                    name=f"Menu (L{menu.line})",
                    label=f"Pilihan Menu: {menu.caption[:25] + '...' if len(menu.caption) > 25 else (menu.caption or f'Line {menu.line}')}",
                    node_type="menu",
                    file=menu.file,
                    line=menu.line,
                    is_ending=False,
                    dialogue=menu.caption,
                    variables=[],
                    code_snippet=f"menu: # line {menu.line}\n  {menu.caption}"
                )
                # Edge from label to menu
                self.graph.add_edge(
                    source_node,
                    menu_node_id,
                    type="sequential",
                    label="buka menu",
                    condition=None
                )

                # Each choice in menu
                for idx, choice in enumerate(menu.choices):
                    choice_node_id = f"choice:{choice.id}"
                    cond_str = f" [{choice.condition}]" if choice.condition else ""
                    choice_label = f"Opsi: \"{choice.text[:20]}...\"{cond_str}"

                    self.graph.add_node(
                        choice_node_id,
                        name=f"Opsi {idx+1}",
                        label=choice_label,
                        node_type="choice",
                        file=menu.file,
                        line=choice.line,
                        is_ending=False,
                        dialogue=choice.text,
                        variables=choice.variables_set,
                        condition=choice.condition,
                        code_snippet=choice.code_snippet
                    )

                    # Edge from menu to choice
                    self.graph.add_edge(
                        menu_node_id,
                        choice_node_id,
                        type="choice_branch",
                        label=f"Pilih: {choice.text[:25]}",
                        condition=choice.condition
                    )

                    # Edge from choice to target
                    if choice.target_jump:
                        target = choice.target_jump
                        if target in all_label_names:
                            target_id = f"label:{target}"
                            self.graph.add_edge(
                                choice_node_id,
                                target_id,
                                type="jump",
                                label=f"jump {target}",
                                condition=choice.condition
                            )
                        else:
                            # Broken jump
                            broken_id = f"broken:{target}"
                            if not self.graph.has_node(broken_id):
                                self.graph.add_node(
                                    broken_id,
                                    name=f"ERROR: {target}",
                                    label=f"BROKEN JUMP: {target}",
                                    node_type="broken_jump",
                                    file=menu.file,
                                    line=choice.line,
                                    is_ending=False,
                                    dialogue=f"Target label '{target}' tidak ditemukan di file mana pun!",
                                    variables=[],
                                    code_snippet=f"jump {target} # label '{target}' tidak ada"
                                )
                            self.graph.add_edge(
                                choice_node_id,
                                broken_id,
                                type="broken_jump",
                                label=f"jump {target} (RUSAK)",
                                condition=choice.condition
                            )
                    elif choice.target_call:
                        target = choice.target_call
                        target_id = f"label:{target}" if target in all_label_names else f"broken:{target}"
                        if target not in all_label_names and not self.graph.has_node(target_id):
                            self.graph.add_node(
                                target_id,
                                name=f"ERROR: {target}",
                                label=f"BROKEN CALL: {target}",
                                node_type="broken_jump",
                                file=menu.file,
                                line=choice.line,
                                is_ending=False,
                                dialogue="",
                                variables=[],
                                code_snippet=f"call {target}"
                            )
                        self.graph.add_edge(
                            choice_node_id,
                            target_id,
                            type="call",
                            label=f"call {target}",
                            condition=choice.condition
                        )
                    elif choice.is_return:
                        # Return directly terminates
                        ret_id = f"ending:return_{choice.id}"
                        self.graph.add_node(
                            ret_id,
                            name="Return / End",
                            label=f"Ending (Return L{choice.line})",
                            node_type="ending_normal",
                            file=menu.file,
                            line=choice.line,
                            is_ending=True,
                            ending_type="normal",
                            dialogue="Game berakhir (return)",
                            variables=[],
                            code_snippet="return"
                        )
                        self.graph.add_edge(
                            choice_node_id,
                            ret_id,
                            type="return",
                            label="return",
                            condition=choice.condition
                        )

            # 2.2 Conditions (If / Elif / Else)
            for cond in label.conditions:
                cond_node_id = f"cond:{cond.id}"
                self.graph.add_node(
                    cond_node_id,
                    name=f"Condition (L{cond.line})",
                    label=f"If/Else: Line {cond.line}",
                    node_type="condition",
                    file=cond.file,
                    line=cond.line,
                    is_ending=False,
                    dialogue="Percabangan Logika Kondisional",
                    variables=[],
                    code_snippet=f"if/elif/else block at line {cond.line}"
                )
                self.graph.add_edge(
                    source_node,
                    cond_node_id,
                    type="condition_check",
                    label="evaluasi kondisi",
                    condition=None
                )

                for branch in cond.branches:
                    if branch.target_jump:
                        target = branch.target_jump
                        if target in all_label_names:
                            target_id = f"label:{target}"
                        else:
                            target_id = f"broken:{target}"
                            if not self.graph.has_node(target_id):
                                self.graph.add_node(
                                    target_id,
                                    name=f"ERROR: {target}",
                                    label=f"BROKEN JUMP: {target}",
                                    node_type="broken_jump",
                                    file=cond.file,
                                    line=branch.line,
                                    is_ending=False,
                                    dialogue=f"Target '{target}' tidak ditemukan!",
                                    variables=[],
                                    code_snippet=f"jump {target}"
                                )
                        self.graph.add_edge(
                            cond_node_id,
                            target_id,
                            type="conditional_jump",
                            label=f"jika [{branch.condition}] -> {target}",
                            condition=branch.condition
                        )

            # 2.3 Direct Jumps
            for target, line_num, cond in label.direct_jumps:
                if target in all_label_names:
                    target_id = f"label:{target}"
                else:
                    target_id = f"broken:{target}"
                    if not self.graph.has_node(target_id):
                        self.graph.add_node(
                            target_id,
                            name=f"ERROR: {target}",
                            label=f"BROKEN JUMP: {target}",
                            node_type="broken_jump",
                            file=label.file,
                            line=line_num,
                            is_ending=False,
                            dialogue=f"Target '{target}' tidak ditemukan!",
                            variables=[],
                            code_snippet=f"jump {target}"
                        )
                self.graph.add_edge(
                    source_node,
                    target_id,
                    type="jump",
                    label=f"jump {target}",
                    condition=cond or None
                )

            # 2.4 Direct Calls
            for target, line_num, cond in label.direct_calls:
                target_id = f"label:{target}" if target in all_label_names else f"broken:{target}"
                if target not in all_label_names and not self.graph.has_node(target_id):
                    self.graph.add_node(
                        target_id,
                        name=f"ERROR: {target}",
                        label=f"BROKEN CALL: {target}",
                        node_type="broken_jump",
                        file=label.file,
                        line=line_num,
                        is_ending=False,
                        dialogue=f"Target '{target}' tidak ditemukan!",
                        variables=[],
                        code_snippet=f"call {target}"
                    )
                self.graph.add_edge(
                    source_node,
                    target_id,
                    type="call",
                    label=f"call {target}",
                    condition=cond or None
                )

            # 2.5 Return statement in label
            if label.has_return and not label.is_ending and not label.direct_jumps:
                ret_node_id = f"ending:return_{name}"
                self.graph.add_node(
                    ret_node_id,
                    name=f"End of {name}",
                    label=f"Return Ending ({name})",
                    node_type="ending_normal",
                    file=label.file,
                    line=label.return_line or label.line,
                    is_ending=True,
                    ending_type="normal",
                    dialogue="Alur berakhir melalui return",
                    variables=[],
                    code_snippet="return"
                )
                self.graph.add_edge(
                    source_node,
                    ret_node_id,
                    type="return",
                    label="return",
                    condition=None
                )

        return self.graph

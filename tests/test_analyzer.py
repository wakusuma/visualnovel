import unittest
import os
from engine.parser import RenPyParser
from engine.graph_builder import GraphBuilder
from engine.analyzer import ReachabilityAnalyzer
from engine.samples import SAMPLES

class TestRenPyReachability(unittest.TestCase):

    def setUp(self):
        self.parser = RenPyParser()
        self.builder = GraphBuilder()

    def test_the_question_reachable(self):
        sample = SAMPLES["the_question"]
        labels = self.parser.parse_scripts(sample["files"])
        graph = self.builder.build_graph(labels, self.parser.all_label_names)
        analyzer = ReachabilityAnalyzer(graph)
        report = analyzer.analyze()

        metrics = report["metrics"]
        self.assertEqual(metrics["node_reachability_rate"], 100.0)
        self.assertEqual(metrics["ending_coverage_rate"], 100.0)
        self.assertEqual(metrics["dead_ends_count"], 0)
        self.assertEqual(metrics["broken_jumps_count"], 0)
        self.assertEqual(metrics["reached_endings"], 2)
        self.assertEqual(len(report["anomalies"]), 0)

    def test_echoes_pre_fix_detects_bugs(self):
        sample = SAMPLES["echoes_pre_fix"]
        labels = self.parser.parse_scripts(sample["files"])
        graph = self.builder.build_graph(labels, self.parser.all_label_names)
        analyzer = ReachabilityAnalyzer(graph)
        report = analyzer.analyze(labels=labels, global_vars=self.parser.global_variables)

        metrics = report["metrics"]
        # Must detect dead end in gua_gelap
        self.assertGreater(metrics["dead_ends_count"], 0)
        # Must detect broken jump in istana_dpn
        self.assertGreater(metrics["broken_jumps_count"], 0)
        # Must detect unreachable node in ruang_rahasia
        self.assertGreater(metrics["unreachable_nodes"], 0)
        # Must detect semantic defect (infeasible guard)
        self.assertGreater(metrics["semantic_defects_count"], 0)
        self.assertGreater(len(report["anomalies"]), 0)

    def test_echoes_post_fix_all_resolved(self):
        sample = SAMPLES["echoes_post_fix"]
        labels = self.parser.parse_scripts(sample["files"])
        graph = self.builder.build_graph(labels, self.parser.all_label_names)
        analyzer = ReachabilityAnalyzer(graph)
        report = analyzer.analyze()

        metrics = report["metrics"]
        self.assertEqual(metrics["node_reachability_rate"], 100.0)
        self.assertEqual(metrics["ending_coverage_rate"], 100.0)
        self.assertEqual(metrics["dead_ends_count"], 0)
        self.assertEqual(metrics["broken_jumps_count"], 0)
        self.assertEqual(metrics["unreached_endings"], 0)
        self.assertEqual(len(report["anomalies"]), 0)
        self.assertEqual(metrics["health_grade"], "A (Valid Penuh / Ideal)")

    def test_automated_narrative_repair_echoes(self):
        sample = SAMPLES["echoes_pre_fix"]
        labels = self.parser.parse_scripts(sample["files"])
        graph = self.builder.build_graph(labels, self.parser.all_label_names)
        analyzer = ReachabilityAnalyzer(graph)
        report = analyzer.analyze(labels=labels, global_vars=self.parser.global_variables)

        # Assert new metrics are computed
        m = report["metrics"]
        self.assertIn("choice_significance_index", m)
        self.assertIn("dialogue_reachability_coverage", m)
        self.assertIn("dead_state_variable_ratio", m)
        self.assertIn("cyclomatic_density", m)
        self.assertIn("path_length_variance", m)

        # Apply Automated Narrative Repair
        from engine.repair import NarrativeRepairEngine
        repair_engine = NarrativeRepairEngine(all_labels=set(labels.keys()))
        repaired_scripts, count, logs = repair_engine.apply_repairs(sample["files"], report["anomalies"])

        self.assertGreaterEqual(count, 2)
        self.assertTrue(any("istana_depan" in log for log in logs))
        self.assertTrue(any("gua_gelap" in log for log in logs))

        # Re-evaluate post-repair
        labels2 = self.parser.parse_scripts(repaired_scripts)
        graph2 = self.builder.build_graph(labels2, self.parser.all_label_names)
        analyzer2 = ReachabilityAnalyzer(graph2)
        report2 = analyzer2.analyze(labels=labels2, global_vars=self.parser.global_variables)

        # Correctness should be 100% (dead-end and broken jump eliminated)
        self.assertEqual(report2["metrics"]["dead_ends_count"], 0)
        self.assertEqual(report2["metrics"]["broken_jumps_count"], 0)
        self.assertEqual(report2["metrics"]["functional_correctness"], 100.0)

if __name__ == "__main__":
    unittest.main()

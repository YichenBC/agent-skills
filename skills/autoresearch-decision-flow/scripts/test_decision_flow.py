#!/usr/bin/env python3
"""Unit tests for autoresearch-decision-flow CLI (stdlib unittest, zero deps)."""
import copy
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

SCRIPT = Path(__file__).resolve().parent / "decision_flow.py"
SAMPLE = Path(__file__).resolve().parent.parent / "examples" / "sample_graph.json"
sys.path.insert(0, str(SCRIPT.parent))
import decision_flow as df  # noqa: E402


class TestDecisionFlow(unittest.TestCase):
    def setUp(self):
        self.sample = json.loads(SAMPLE.read_text(encoding="utf-8"))

    def test_sample_validates_cleanly(self):
        self.assertEqual(df.validate_graph(self.sample), [])

    def test_rejection_requires_setting_and_reopen_if(self):
        bad = copy.deepcopy(self.sample)
        bad["conditional_rejections"][0]["exact_setting"] = ""
        bad["conditional_rejections"][0]["reopen_if"] = "   "
        errs = df.validate_graph(bad)
        self.assertTrue(any("exact_setting" in e for e in errs))
        self.assertTrue(any("reopen_if" in e for e in errs))

    def test_external_prior_requires_citation_and_valid_links(self):
        bad = copy.deepcopy(self.sample)
        bad["external_priors"][0]["citation"] = ""
        bad["external_priors"][0]["linked_nodes"] = ["NON_EXISTENT"]
        errs = df.validate_graph(bad)
        self.assertTrue(any("citation" in e for e in errs))
        self.assertTrue(any("NON_EXISTENT" in e for e in errs))

    def test_queued_node_requires_unlock_gate(self):
        bad = copy.deepcopy(self.sample)
        bad["layers"][-1]["nodes"][0]["unlock_gate"] = ""
        errs = df.validate_graph(bad)
        self.assertTrue(any("unlock_gate" in e for e in errs))

    def test_dag_cycle_and_invalid_parent_rejected(self):
        bad_parent = copy.deepcopy(self.sample)
        bad_parent["layers"][1]["nodes"][0]["parents"] = ["GHOST"]
        self.assertTrue(any("GHOST" in e for e in df.validate_graph(bad_parent)))

        cyclic = copy.deepcopy(self.sample)
        cyclic["layers"][0]["nodes"][0]["parents"] = ["N4"]
        self.assertTrue(any("Cycle detected" in e for e in df.validate_graph(cyclic)))

    def test_summary_renders_compact_ascii_tree_and_memory(self):
        s = df.build_summary(self.sample)
        self.assertLess(len(s), 3000)
        self.assertIn("Decision Tree", s)
        self.assertIn("├─", s)
        self.assertIn("└─", s)
        self.assertIn("REOPEN IF", s)
        self.assertIn("NVIDIA M2R", s)
        self.assertIn("g3_1180_clay_blind", s)

    def test_html_contains_svg_dag_and_resolved_edges(self):
        html_out = df.render_html(self.sample)
        self.assertIn('id="dagSvg"', html_out)
        self.assertIn('"_resolved_edges"', html_out)
        self.assertIn("cross-arch 1.3B distill", html_out)
        self.assertIn("数据流 →", html_out)

    def test_cli_init_patch_render_summary_roundtrip(self):
        with tempfile.TemporaryDirectory() as td:
            tdp = Path(td)
            gpath = tdp / "graph.json"
            hpath = tdp / "flow.html"
            mpath = tdp / "LEDGER.md"

            subprocess.run([sys.executable, str(SCRIPT), "init", str(gpath), "--title", "Test Campaign"], check=True)
            subprocess.run([
                sys.executable, str(SCRIPT), "patch", str(gpath),
                "--op", "add_layer",
                "--data", json.dumps({"title": "Stage 1", "nodes": [{"id": "N1", "status": "live", "title": "Baseline"}]}),
            ], check=True)
            subprocess.run([
                sys.executable, str(SCRIPT), "patch", str(gpath),
                "--op", "add_prior",
                "--data", json.dumps({
                    "id": "P1", "source_type": "survey",
                    "citation": "Video Models as Generative Renderers (Sec. 4.2)",
                    "takeaway": "Index Clean KV by external entity ID + canonical surface coords.",
                    "applicability": "Streaming multi-entity scenes with revisits",
                    "status": "queued", "linked_nodes": ["N1"]
                }),
                "--render-html", str(hpath), "--render-md", str(mpath),
            ], check=True)
            subprocess.run([sys.executable, str(SCRIPT), "validate", str(gpath)], check=True)
            res = subprocess.run([sys.executable, str(SCRIPT), "summary", str(gpath)], check=True, capture_output=True, text=True)
            self.assertIn("Video Models as Generative Renderers", res.stdout)
            self.assertIn("Clean KV", hpath.read_text(encoding="utf-8"))
            self.assertIn("Decision Tree & Dataflow Topology", mpath.read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()

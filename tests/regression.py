"""Exercise the component CLIs as independent processes."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
SAMPLE = ROOT / "scenarios/gomall"
FULL = "--full" in sys.argv


def invoke(script, *args, data=""):
    return subprocess.run([sys.executable, "-B", ROOT / "repos" / script, *args],
                          cwd=ROOT, text=True, input=data, capture_output=True)


def collect(spans):
    return invoke("AgentVision/aggregate.py", data="\n".join(map(json.dumps, spans)))


class Regression(unittest.TestCase):
    def setUp(self):
        self.spans = [json.loads(line) for line in (SAMPLE / "spans.jsonl").read_text().splitlines()]

    def test_order_and_duplicate(self):
        result = collect(self.spans)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout, collect(self.spans[::-1] + self.spans).stdout)
        self.assertEqual(len(json.loads(result.stdout)["ops"]), 2)

    def test_conflict(self):
        result = collect(self.spans + [dict(self.spans[0], revision=100)])
        self.assertIn("conflicting span", result.stderr)
        self.assertNotEqual(result.returncode, 0)

    def test_cross_session(self):
        self.spans[0]["session_id"] = "support"
        self.assertIn("multiple sessions", collect(self.spans).stderr)

    def test_orphan(self):
        self.spans[0]["parent_id"] = "missing"
        self.assertIn("missing parent", collect(self.spans).stderr)

    def test_guess_without_evidence(self):
        result = invoke("onto_benchmark/evaluate.py", "repos/onto_benchmark/cases/gomall",
                        data=collect(self.spans[1:]).stdout)
        self.assertEqual(result.returncode, 1)
        scores = json.loads(result.stdout)
        self.assertFalse(scores["catalog-ops"]["passed"])
        self.assertTrue(scores["catalog-support"]["passed"])

    @unittest.skipUnless(FULL, "requires OpsSemantica")
    def test_broken_graph(self):
        graph = json.loads((SAMPLE / "graph.json").read_text())
        graph["edges"][0]["target"] = "missing"
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "graph.json"
            path.write_text(json.dumps(graph))
            result = invoke("OpsSemantica/cli/ops.py", path, "product:42")
            self.assertNotEqual(result.returncode, 0)
            self.assertIn("dangling edge", result.stderr)


if __name__ == "__main__":
    unittest.main(argv=[sys.argv[0]], verbosity=2)

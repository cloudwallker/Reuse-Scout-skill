import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "skills/reuse-scout/scripts"))
from compare_candidates import compare


class EvidenceQueueTests(unittest.TestCase):
    def test_only_unresolved_candidates_need_research(self):
        data = {"required": ["offline", "license"], "candidates": [
            {"name": "A", "checks": {"offline": {"result": "fail", "source": "demo"}}},
            {"name": "B", "checks": {}},
            {"name": "C", "checks": {"offline": {"result": "pass", "source": "demo"}}}]}
        self.assertEqual(compare(data, evidence_queue=True), {"offline": ["B"], "license": ["B", "C"]})
        self.assertEqual(compare(data)[0]["status"], "excluded")

    def test_queue_still_validates_declared_proofs(self):
        data = {"required": ["offline"], "candidates": [
            {"name": "A", "checks": {"offline": {"result": "pass", "source": " "}}}]}
        with self.assertRaises(ValueError):
            compare(data, evidence_queue=True)

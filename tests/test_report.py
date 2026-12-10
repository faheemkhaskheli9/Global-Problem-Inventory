import unittest
import tempfile
from pathlib import Path
from experiments.run_all import run
from experiments.report import load,compare


class ReportTests(unittest.TestCase):
    def test_verified_summary(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp)/"run"
            run(root,["AI-03"])
            report=load(root)
            self.assertEqual(len(report["missing"]),7)
            self.assertTrue(report["runs"]["AI-03"]["metrics"])
            self.assertFalse(compare(report,report)[0]["changes"])

    def test_tamper(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp)/"run"
            run(root,["AI-03"])
            (root/"AI-03.json").write_text("{}")
            with self.assertRaisesRegex(ValueError,"Checksum mismatch"):
                load(root)

    def test_gate_regression(self):
        old={"python":"x","platform":"x","tracked_changes":False,"inputs":{},
             "runner_sha256":"x","runs":{"SIM-14":{"source_sha256":"x","status":"ok","assessment":"pass","metrics":{}}}}
        new={**old,"runs":{"SIM-14":{**old["runs"]["SIM-14"],"assessment":"fail"}}}
        self.assertTrue(compare(old,new)[0]["acceptance_regression"])

import json
import tempfile
import unittest
from pathlib import Path
from experiments.run_all import run, digest, PILOTS


class RunnerTests(unittest.TestCase):
    def test_inventory(self):
        self.assertEqual(len(PILOTS),8)

    def test_capture(self):
        with tempfile.TemporaryDirectory() as tmp:
            out=Path(tmp)/"run"
            manifest=run(out,["AI-03","AI-04"])
            self.assertEqual(json.loads((out/"manifest.json").read_text()),manifest)
            for row in manifest["runs"]:
                self.assertEqual(row["status"],"ok")
                self.assertEqual(row["assessment"],"descriptive_only")
                self.assertEqual(row["output_sha256"],digest(out/row["output"]))
            with self.assertRaises(FileExistsError):
                run(out,["AI-03"])

    def test_timeout(self):
        with tempfile.TemporaryDirectory() as tmp:
            from unittest.mock import patch
            import subprocess
            from experiments.run_all import run_one
            with patch("experiments.run_all.subprocess.run",
                       side_effect=subprocess.TimeoutExpired("pilot",1)):
                self.assertEqual(run_one("AI-03",Path(tmp),1)["status"],"timeout")

"""Regression test for the reviewed, permanently archived pilot run."""
import hashlib
import json
import unittest
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ARCHIVE = ROOT / "results" / "6f04ac1" / "pilot-artifact.zip"
DIGEST = "8418c4cac3ec5e0dd12750b0a800ed1ded1e93c2f1aa486e06404e444ab6d264"
SOURCE_COMMIT = "6f04ac143c3bf46297c95676f6fe01fcd3b8c638"
PROBLEMS = {"AI-02", "AI-03", "AI-04", "AI-05", "AI-19", "CMP-05", "SCI-03", "SIM-14"}


class ArchivedPilotTests(unittest.TestCase):
    def test_original_archive_integrity(self):
        self.assertEqual(hashlib.sha256(ARCHIVE.read_bytes()).hexdigest(), DIGEST)
        with zipfile.ZipFile(ARCHIVE) as z:
            manifest = json.loads(z.read("manifest.json"))
            self.assertEqual(manifest["commit"], SOURCE_COMMIT)
            self.assertFalse(manifest["tracked_changes"])
            runs = manifest["runs"]
            self.assertEqual(len(runs), len(PROBLEMS))
            self.assertEqual({r["problem_id"] for r in runs}, PROBLEMS)
            expected = {"manifest.json", "summary.json"}
            for run in runs:
                self.assertEqual(run["status"], "ok")
                self.assertEqual(run["returncode"], 0)
                for field, suffix in (("output", ".json"), ("stderr", ".stderr")):
                    name = run["problem_id"] + suffix
                    self.assertEqual(run[field], name)
                    expected.add(name)
                    self.assertEqual(hashlib.sha256(z.read(name)).hexdigest(),
                                     run[field + "_sha256"])
            self.assertEqual(sorted(z.namelist()), sorted(expected))
            self.assertEqual({r["problem_id"] for r in runs if r["assessment"] == "pass"},
                             {"SCI-03", "SIM-14"})

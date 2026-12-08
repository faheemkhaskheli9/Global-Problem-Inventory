import json
import tempfile
import unittest
from pathlib import Path

from scripts.validate_registry import validate


class RegistryTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        (self.root / "data").mkdir()
        self.directory = self.root / "fields/AI"
        self.directory.mkdir(parents=True)
        self.data = {"fields": [{"code": "AI", "name": "AI", "problems": [
            {"id": "AI-01", "title": "Memory", "priority": "P0", "status": "unvalidated"}
        ]}]}
        self.write_data()
        (self.directory / "README.md").write_text("# AI\n| [AI-01](AI-01.md) | Memory | P0 |\n")
        self.record = self.directory / "AI-01.md"
        self.record.write_text("# AI-01: Memory\n- Field: AI\n- Priority: P0\n- Status: unvalidated\n## Problem definition\n## Evidence and existing approaches\n## Research gap and dependencies\n## Proposed contribution\n## Evaluation\n")

    def write_data(self):
        (self.root / "data/problems.json").write_text(json.dumps(self.data))

    def test_valid(self):
        self.assertEqual(validate(self.root), [])

    def test_duplicate(self):
        problems = self.data["fields"][0]["problems"]
        problems.append(dict(problems[0]))
        self.write_data()
        self.assertTrue(any("duplicate ID" in e for e in validate(self.root)))

    def test_missing(self):
        self.record.unlink()
        self.assertIn("Missing record: AI-01", validate(self.root))

    def test_drift(self):
        self.record.write_text(self.record.read_text().replace("P0", "P1"))
        self.assertTrue(any("missing - Priority: P0" in e for e in validate(self.root)))

    def test_orphan(self):
        (self.directory / "AI-99.md").touch()
        self.assertTrue(any("Unexpected record" in e for e in validate(self.root)))

    def test_index_drift(self):
        (self.directory / "README.md").write_text("# AI\n")
        self.assertIn("Index mismatch: AI", validate(self.root))

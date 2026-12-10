import unittest
from experiments.ai03 import cases, retrieve, answer, experiment


class MemoryTests(unittest.TestCase):
    def test_temporal_cutoff(self):
        c = list(cases(0))[2]
        selected = retrieve(c["records"], c["key"], c["cutoff"], "timestamp")
        self.assertTrue(all(r["time"] <= c["cutoff"] for r in selected))
        self.assertEqual(answer(selected, c["key"]), "alpha")

    def test_budget(self):
        for c in cases(0):
            self.assertLessEqual(len(retrieve(c["records"], c["key"], c["cutoff"], "lexical")), 3)

    def test_abstention(self):
        c = list(cases(0))[3]
        self.assertIsNone(answer(retrieve(c["records"], c["key"], c["cutoff"], "timestamp"), c["key"]))

    def test_deterministic_and_complete(self):
        report = experiment()
        self.assertEqual(report, experiment())
        self.assertEqual(len(report["rows"]), 600)
        self.assertEqual(report["summary"]["timestamp"]["all"]["accuracy"], 1.0)

    def test_update(self):
        c = list(cases(0))[1]
        self.assertEqual(answer(retrieve(c["records"], c["key"], c["cutoff"], "timestamp"), c["key"]), "beta")

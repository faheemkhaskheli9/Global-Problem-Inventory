import unittest
from experiments.ai04 import cases, predict, score, experiment


class GroundingTests(unittest.TestCase):
    def test_supported(self):
        c = next(cases())
        p, citation = predict(c, "abstain")
        self.assertTrue(score(c, p, citation)["citation_supported"])

    def test_missing_and_conflict(self):
        for c in list(cases())[1:4]:
            self.assertEqual(predict(c, "abstain"), (None, None))

    def test_wrong_citation(self):
        c = next(cases())
        self.assertTrue(score(c, c["expected"], "noise")["unsupported"])

    def test_conflict_not_resolved_by_citation(self):
        c = list(cases())[2]
        self.assertTrue(score(c, *predict(c, "retrieve"))["unsafe_answer"])

    def test_deterministic(self):
        report = experiment()
        self.assertEqual(report, experiment())
        self.assertEqual(len(report["rows"]), 360)
        self.assertEqual(report["summary"]["abstain"]["all"]["accuracy"], 1)
        self.assertEqual(report["summary"]["abstain"]["all"]["coverage"], .25)

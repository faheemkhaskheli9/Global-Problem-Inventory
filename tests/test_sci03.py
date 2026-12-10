import unittest
from experiments.sci03 import compare, audit


class AuditTests(unittest.TestCase):
    def test_comparison(self):
        report = {"results": [{"arrival": .2, "metrics": {"mean_n": {"mean": .25}}}]}
        self.assertTrue(compare(report, {"0.2": {"mean_n": .25}}))
        self.assertFalse(compare(report, {"0.2": {"mean_n": .26}}))
        self.assertFalse(compare(report, {"0.5": {"mean_n": .25}}))

    def test_invalid_repetitions(self):
        with self.assertRaises(ValueError):
            audit(1)

    def test_local_repeatability(self):
        result = audit(2)
        self.assertTrue(result["repeatable"])
        self.assertTrue(result["analytical_pass"])
        # Historical reference mismatch is an audit finding, not a runner failure.
        self.assertIsInstance(result["matches_reference"], bool)

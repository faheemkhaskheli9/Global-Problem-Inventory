import unittest
from experiments.ai05 import run, experiment, POLICIES, BUDGET


class AgentTests(unittest.TestCase):
    def test_budget(self):
        for seed in range(100):
            for policy in POLICIES:
                self.assertLessEqual(run(seed, policy)["calls"], BUDGET)

    def test_verify_no_duplicate(self):
        for seed in range(300):
            self.assertFalse(run(seed, "verify")["duplicate"])

    def test_retry_can_duplicate(self):
        self.assertTrue(any(run(seed, "retry")["duplicate"] for seed in range(100)))

    def test_repeatable(self):
        self.assertEqual(run(8, "verify"), run(8, "verify"))

    def test_complete(self):
        self.assertEqual(len(experiment()["rows"]), 900)

import unittest
from experiments.ai02 import experiment, run, probabilities, dataset


class ContinualTests(unittest.TestCase):
    def test_probabilities(self):
        self.assertAlmostEqual(sum(probabilities([[0, 0, 0]]*4, (1, 2, 1))), 1)

    def test_dataset(self):
        self.assertEqual(len(dataset(1, 10)), 4)
        self.assertNotEqual(dataset(1, 10), dataset(10001, 10))

    def test_repeatability_and_budget(self):
        a = run(0, "replay")
        self.assertEqual(a, run(0, "replay"))
        self.assertEqual(a["replay_examples"], 20)

    def test_complete(self):
        r = experiment()
        self.assertEqual(len(r["rows"]), 20)
        for row in r["rows"]:
            self.assertTrue(0 <= row["average"] <= 1)
            self.assertAlmostEqual(row["forgetting"], row["before"]-row["old"])

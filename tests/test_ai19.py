import unittest
from experiments.ai19 import kappa, choose, experiment


class JudgeTests(unittest.TestCase):
    def test_kappa(self):
        self.assertEqual(kappa([0,1], [0,1]), 1)
        self.assertEqual(kappa([0,1], [1,0]), -1)
        self.assertIsNone(kappa([1,1], [1,1]))

    def test_invalid(self):
        with self.assertRaises(ValueError):
            kappa([], [])

    def test_swap(self):
        self.assertEqual(choose(1,0,0,.1), 1-choose(0,1,0,-.1))

    def test_deterministic(self):
        r = experiment()
        self.assertEqual(r, experiment())
        self.assertEqual(len(r["rows"]), 2000)

    def test_bias_detection(self):
        r = experiment()["summary"]
        self.assertEqual(r["neutral"]["all"]["swap_disagreement"], 0)
        self.assertGreater(r["position_biased"]["all"]["swap_disagreement"], 0)

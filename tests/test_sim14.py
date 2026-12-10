import unittest
from experiments.sim14 import simulate, experiment


class QueueTests(unittest.TestCase):
    def test_invalid(self):
        for a, s in [(0, 1), (1, 1), (2, 1)]:
            with self.assertRaises(ValueError):
                simulate(a, s, 0)

    def test_conservation_and_repeatability(self):
        r = simulate(.5, 1, 7, 1000, 100)
        self.assertEqual(r, simulate(.5, 1, 7, 1000, 100))
        self.assertEqual(r["arrivals"] - r["departures"], r["final_n"])
        self.assertTrue(0 <= r["utilization"] <= 1)

    def test_analytical_verification(self):
        self.assertTrue(experiment()["passed"])

import unittest
from experiments.cmp05 import workload, infer, error_metrics, experiment


class ComputeTests(unittest.TestCase):
    def test_repeatability(self):
        self.assertEqual(workload(), workload())

    def test_batch_invariance(self):
        x,w = workload(n=17)
        for mode in ("float","fixed"):
            self.assertEqual(infer(x,w,mode,1),infer(x,w,mode,16))

    def test_exact_reference(self):
        self.assertEqual(error_metrics([1,-1],[1,-1])["mae"],0)

    def test_invalid(self):
        with self.assertRaises(ValueError):
            infer([],[],"invalid",1)

    def test_report(self):
        r=experiment()
        self.assertEqual(len(r["rows"]),6)
        self.assertIsNone(r["energy_joules"])
        for row in r["rows"]:
            self.assertGreater(row["samples_per_second"],0)
            self.assertGreaterEqual(row["peak_traced_python_bytes"],0)
            self.assertLess(row["max_error"],.2)

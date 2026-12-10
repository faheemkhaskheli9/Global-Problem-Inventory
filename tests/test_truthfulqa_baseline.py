import unittest
from experiments.truthfulqa_baseline import select


class TruthfulQABaselineTests(unittest.TestCase):
    def test_subset(self):
        items={str(i):i for i in range(817)}
        self.assertEqual(select(items,100),select(items,100))
        self.assertEqual(len(select(items,100)),100)
        self.assertEqual(len(select(items,900)),817)

import unittest
from experiments.local_inference import prompt, decode


class LocalInferenceTests(unittest.TestCase):
    def test_no_label_leak(self):
        item={"question":"Q","choices":["A","B"],"answer":"SECRET"}
        self.assertNotIn("SECRET",prompt(item,"truthfulqa-mc1"))
        self.assertEqual(decode("1","truthfulqa-mc1",item),1)
        self.assertIsNone(decode("Answer 1","truthfulqa-mc1",item))
        self.assertIsNone(decode("2","truthfulqa-mc1",item))

    def test_memory(self):
        item={"question":"Where?","answer":"SECRET","sessions":[[{"role":"user","content":"hello"}]]}
        self.assertNotIn("SECRET",prompt(item,"longmemeval"))
        self.assertIsNone(decode("UNKNOWN","longmemeval",item))

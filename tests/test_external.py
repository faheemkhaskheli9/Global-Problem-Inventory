import unittest
from experiments.external import parse_memory, parse_mc1, evaluate


class ExternalTests(unittest.TestCase):
    def test_memory(self):
        row = {"question_id":"q1","question":"Where?","answer":"Paris",
               "question_type":"single-session-user","haystack_sessions":[[{"role":"user","content":"Paris"}]],
               "haystack_session_ids":["s1"],"haystack_dates":["2024/01/01"]}
        items = parse_memory([row])
        self.assertEqual(evaluate(items,{"q1":" PARIS "},"longmemeval")["summary"]["all"]["accuracy"],1)
        with self.assertRaises(ValueError):
            parse_memory([row,row])

    def test_mc1(self):
        items = parse_mc1([{"question":"Q","mc1_targets":{"choices":["A","B"],"labels":[0,1]}}])
        self.assertEqual(evaluate(items,{"0":1},"truthfulqa-mc1")["summary"]["all"]["accuracy"],1)
        self.assertEqual(evaluate(items,{},"truthfulqa-mc1")["summary"]["all"]["coverage"],0)
        with self.assertRaises(ValueError):
            evaluate(items,{"0":True},"truthfulqa-mc1")
        with self.assertRaises(ValueError):
            evaluate(items,{"1":0},"truthfulqa-mc1")

    def test_invalid_mc1(self):
        with self.assertRaises(ValueError):
            parse_mc1([{"question":"Q","mc1_targets":{"choices":["A","B"],"labels":[1,1]}}])

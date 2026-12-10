import unittest
from scripts.research import validate, rank, graph


class ResearchTests(unittest.TestCase):
    def setUp(self):
        self.registry = {"fields": [{"problems": [{"id": "AI-01"}, {"id": "AI-02"}]}]}
        self.e = {"id": "E1", "problem_id": "AI-01", "claim": "Fixture",
                  "source": "https://example.org", "locator": "section 1",
                  "published": "2020-01-01", "accessed": "2026-01-01",
                  "kind": "test fixture", "limitations": "synthetic"}
        self.data = {"evidence": [self.e], "scores": [], "edges": []}

    def edge(self, a, b):
        return {"source": a, "target": b, "relation": "requires",
                "rationale": "fixture", "evidence_ids": ["E1"]}

    def score(self):
        return {"problem_id": "AI-01", "blocked": False, "blocker": "",
                "dimensions": {k: {"value": v, "rationale": "fixture", "evidence_ids": ["E1"]}
                               for k, v in zip(("impact", "feasibility", "cost", "neglectedness"), (5, 4, 3, 2))}}

    def test_empty(self):
        self.assertEqual(validate(self.registry, {"evidence": [], "scores": [], "edges": []}), [])

    def test_cycle(self):
        self.data["edges"] = [self.edge("AI-01", "AI-02"), self.edge("AI-02", "AI-01")]
        self.assertIn("Cycle in prerequisite graph", validate(self.registry, self.data))

    def test_dangling(self):
        self.data["edges"] = [self.edge("AI-01", "AI-99")]
        self.assertTrue(validate(self.registry, self.data))

    def test_unsupported(self):
        self.data["scores"] = [self.score()]
        self.data["scores"][0]["dimensions"]["impact"]["evidence_ids"] = []
        self.assertTrue(validate(self.registry, self.data))

    def test_rank(self):
        self.data["scores"] = [self.score()]
        self.assertEqual(validate(self.registry, self.data), [])
        self.assertEqual(rank(self.data)[0]["weighted"], 4)
        self.assertEqual(rank(self.data)[0]["equal_weight"], 3.5)

    def test_blocked(self):
        self.data["scores"] = [self.score()]
        self.data["scores"][0].update(blocked=True, blocker="fixture")
        self.assertEqual(rank(self.data), [])

    def test_graph(self):
        self.data["edges"] = [self.edge("AI-01", "AI-02")]
        self.assertEqual(validate(self.registry, self.data), [])
        self.assertIn('"AI-01" -> "AI-02" [label="requires"]', graph(self.data))

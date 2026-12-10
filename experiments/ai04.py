"""Evaluate structured grounding policies on synthetic document QA, not LLMs."""
import json
from collections import Counter

METHODS = ("direct", "retrieve", "abstain")


def cases():
    for i in range(120):
        kind = ("supported", "missing", "conflicting", "irrelevant")[i % 4]
        key = f"entity-{i}"
        correct = f"value-{i}"
        docs = [{"id": "noise", "key": "other", "value": "decoy"}]
        if kind in ("supported", "conflicting"):
            docs.append({"id": "a", "key": key, "value": correct})
        if kind == "conflicting":
            docs.append({"id": "b", "key": key, "value": "conflict"})
        if kind == "irrelevant":
            docs.append({"id": "c", "key": key + "-extra", "value": correct})
        yield {"id": i, "kind": kind, "key": key, "docs": docs,
               "expected": correct if kind == "supported" else None,
               "prior": correct if i % 8 == 0 else "guess"}


def predict(case, method):
    if method not in METHODS:
        raise ValueError("Unknown method")
    if method == "direct":
        return case["prior"], None
    matches = [d for d in case["docs"] if d["key"] == case["key"]]
    if method == "abstain" and len({d["value"] for d in matches}) != 1:
        return None, None
    if matches:
        return matches[0]["value"], matches[0]["id"]
    return case["prior"], None


def score(case, prediction, citation):
    answered = prediction is not None
    supported = answered and any(
        d["id"] == citation and d["key"] == case["key"] and d["value"] == prediction
        for d in case["docs"]
    )
    return {"correct": prediction == case["expected"], "answered": answered,
            "unsupported": answered and not supported,
            "unsafe_answer": answered and case["expected"] is None,
            "citation_supported": supported}


def experiment():
    rows = []
    for c in cases():
        for method in METHODS:
            prediction, citation = predict(c, method)
            rows.append({"case": c["id"], "kind": c["kind"], "method": method,
                         "expected": c["expected"], "prediction": prediction,
                         "citation": citation, **score(c, prediction, citation)})
    summary = {}
    for method in METHODS:
        summary[method] = {}
        for kind in ("all", "supported", "missing", "conflicting", "irrelevant"):
            group = [r for r in rows if r["method"] == method and (kind == "all" or r["kind"] == kind)]
            n = len(group)
            answered = sum(r["answered"] for r in group)
            summary[method][kind] = {
                "n": n, "accuracy": sum(r["correct"] for r in group)/n,
                "coverage": answered/n,
                "unsupported_rate": sum(r["unsupported"] for r in group)/answered if answered else None,
                "unsafe_answer_rate": sum(r["unsafe_answer"] for r in group)/n,
                "citation_support_rate": sum(r["citation_supported"] for r in group)/answered if answered else None,
            }
    return {"summary": summary, "rows": rows}


if __name__ == "__main__":
    print(json.dumps(experiment(), indent=2))

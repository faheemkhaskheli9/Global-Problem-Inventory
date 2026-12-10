"""Synthetic structured-memory retrieval pilot, not LongMemEval."""
import json
import random
import re

METHODS = ("recent", "lexical", "timestamp")
SEEDS = tuple(range(10))
BUDGET = 3


def tokens(text):
    return set(re.findall(r"[a-z0-9]+", text.lower()))


def retrieve(records, query, cutoff, method, budget=BUDGET):
    if method not in METHODS or budget < 1:
        raise ValueError("Invalid method or budget")
    visible = [r for r in records if r["time"] <= cutoff]
    q = tokens(query)
    if method == "recent":
        key = lambda r: (-r["time"], r["id"])
    elif method == "lexical":
        key = lambda r: (-len(q & tokens(r["key"])), r["time"], r["id"])
    else:
        key = lambda r: (-len(q & tokens(r["key"])), -r["time"], r["id"])
    return sorted(visible, key=key)[:budget]


def answer(records, key):
    matches = [r for r in records if r["key"] == key]
    return matches[0]["value"] if matches else None


def cases(seed):
    rng = random.Random(seed)
    for i in range(20):
        category = ("retention", "update", "historical", "abstention")[i % 4]
        key = f"subject{i} location"
        records = [{"id": "old", "time": 0, "key": key, "value": "alpha"}]
        for t in range(1, 12):
            records.append({"id": f"d{t}", "time": t,
                            "key": f"other{rng.randrange(10000)} location", "value": "noise"})
        if category in ("update", "historical"):
            records.append({"id": "new", "time": 6, "key": key, "value": "beta"})
        cutoff = 4 if category == "historical" else 11
        if category == "abstention":
            key = f"unknown{i} location"
        expected = None if category == "abstention" else "beta" if category == "update" else "alpha"
        target = None if expected is None else "new" if expected == "beta" else "old"
        rng.shuffle(records)
        yield {"id": f"{seed}-{i}", "category": category, "key": key,
               "cutoff": cutoff, "expected": expected, "target": target, "records": records}


def experiment():
    rows = []
    for seed in SEEDS:
        for c in cases(seed):
            for method in METHODS:
                selected = retrieve(c["records"], c["key"], c["cutoff"], method)
                prediction = answer(selected, c["key"])
                rows.append({"case": c["id"], "category": c["category"], "method": method,
                             "expected": c["expected"], "prediction": prediction,
                             "retrieved": [r["id"] for r in selected],
                             "correct": prediction == c["expected"],
                             "recall": None if c["target"] is None else any(r["id"] == c["target"] for r in selected),
                             "stale": c["category"] == "update" and prediction == "alpha"})
    summary = {}
    for method in METHODS:
        group = [r for r in rows if r["method"] == method]
        summary[method] = {}
        for category in ("all", "retention", "update", "historical", "abstention"):
            subset = [r for r in group if category == "all" or r["category"] == category]
            relevant = [r for r in subset if r["recall"] is not None]
            summary[method][category] = {"n": len(subset),
                "accuracy": sum(r["correct"] for r in subset)/len(subset),
                "recall_at_3": sum(r["recall"] for r in relevant)/len(relevant) if relevant else None,
                "stale_count": sum(r["stale"] for r in subset)}
    return {"seeds": SEEDS, "record_budget": BUDGET, "summary": summary, "rows": rows}


if __name__ == "__main__":
    print(json.dumps(experiment(), indent=2))

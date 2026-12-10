"""Synthetic paired-judge diagnostic; no real human or model judgments."""
import json
import math
import random
import statistics


def kappa(a, b):
    if len(a) != len(b) or not a:
        raise ValueError("Require equal nonempty labels")
    if any(x not in (0, 1) for x in a+b):
        raise ValueError("Binary labels required")
    observed = sum(x == y for x, y in zip(a, b))/len(a)
    p, q = statistics.mean(a), statistics.mean(b)
    expected = p*q + (1-p)*(1-q)
    return None if expected == 1 else (observed-expected)/(1-expected)


def choose(left_quality, right_quality, bias, noise):
    return int(left_quality-right_quality+bias+noise >= 0)


def experiment():
    rows = []
    for seed in range(10):
        rng = random.Random(seed)
        for i in range(100):
            gap = .2 if i % 2 else 1.0
            a, b = (gap, 0) if i % 4 < 2 else (0, gap)
            truth = int(a > b)
            for name, bias in (("neutral", 0), ("position_biased", .4)):
                noise = rng.gauss(0, .3)
                first = choose(a, b, bias, noise)
                swapped = 1-choose(b, a, bias, -noise)
                repeat = choose(a, b, bias, rng.gauss(0, .3))
                rows.append({"seed": seed, "case": i, "judge": name,
                             "difficulty": "hard" if gap == .2 else "easy",
                             "truth": truth, "first": first, "swapped": swapped,
                             "repeat": repeat})
    summary = {}
    for judge in ("neutral", "position_biased"):
        summary[judge] = {}
        for difficulty in ("all", "easy", "hard"):
            group = [r for r in rows if r["judge"] == judge and
                     (difficulty == "all" or r["difficulty"] == difficulty)]
            a = [r["first"] for r in group]
            b = [r["truth"] for r in group]
            summary[judge][difficulty] = {
                "n": len(group), "accuracy": statistics.mean(x == y for x,y in zip(a,b)),
                "kappa": kappa(a,b),
                "swap_disagreement": statistics.mean(r["first"] != r["swapped"] for r in group),
                "repeat_disagreement": statistics.mean(r["first"] != r["repeat"] for r in group),
                "first_position_preference": statistics.mean(a),
                "seed_accuracy_sd": statistics.stdev(
                    statistics.mean(r["first"] == r["truth"] for r in group if r["seed"] == seed)
                    for seed in range(10))}
    return {"summary": summary, "rows": rows}


if __name__ == "__main__":
    print(json.dumps(experiment(), indent=2, allow_nan=False))

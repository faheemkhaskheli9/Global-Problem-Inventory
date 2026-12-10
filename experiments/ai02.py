"""CPU-only class-incremental softmax smoke test on synthetic features."""
import json
import math
import random
import statistics

METHODS = ("sequential", "replay", "ewc", "joint")
SEEDS = range(5)
CLASSES = 4
DIM = 2
EPOCHS = 12
LR = .08
REPLAY_PER_CLASS = 10


def dataset(seed, count):
    rng = random.Random(seed)
    centers = ((-2, -2), (-2, 2), (2, -2), (2, 2))
    return [[((rng.gauss(x, .8), rng.gauss(y, .8), 1.0), c)
             for _ in range(count)] for c, (x, y) in enumerate(centers)]


def probabilities(w, x):
    logits = [sum(a*b for a, b in zip(row, x)) for row in w]
    exps = [math.exp(v-max(logits)) for v in logits]
    return [v/sum(exps) for v in exps]


def gradient(w, sample):
    x, y = sample
    p = probabilities(w, x)
    return [[(p[c] - (c == y))*v for v in x] for c in range(CLASSES)]


def train(w, data, rng, anchor=None, fisher=None):
    data = list(data)
    for _ in range(EPOCHS):
        rng.shuffle(data)
        for sample in data:
            g = gradient(w, sample)
            for c in range(CLASSES):
                for j in range(DIM+1):
                    penalty = 0 if anchor is None else 10*fisher[c][j]*(w[c][j]-anchor[c][j])
                    w[c][j] -= LR*(g[c][j]+penalty)


def accuracy(w, data):
    return sum(max(range(CLASSES), key=lambda c: probabilities(w, x)[c]) == y
               for x, y in data)/len(data)


def run(seed, method):
    if method not in METHODS:
        raise ValueError("unknown method")
    rng = random.Random(seed)
    train_sets = dataset(seed, 60)
    test_sets = dataset(seed+10000, 100)
    tasks = [train_sets[0]+train_sets[1], train_sets[2]+train_sets[3]]
    tests = [test_sets[0]+test_sets[1], test_sets[2]+test_sets[3]]
    w = [[0.0]*(DIM+1) for _ in range(CLASSES)]
    train(w, tasks[0], rng)
    before = accuracy(w, tests[0])
    anchor = [row[:] for row in w]
    fisher = [[0.0]*(DIM+1) for _ in range(CLASSES)]
    for sample in tasks[0]:
        g = gradient(w, sample)
        for c in range(CLASSES):
            for j in range(DIM+1):
                fisher[c][j] += g[c][j]**2/len(tasks[0])
    data = tasks[1]
    if method == "replay":
        data = data + train_sets[0][:REPLAY_PER_CLASS] + train_sets[1][:REPLAY_PER_CLASS]
    elif method == "joint":
        w = [[0.0]*(DIM+1) for _ in range(CLASSES)]
        data = tasks[0]+tasks[1]
    train(w, data, rng, anchor if method == "ewc" else None, fisher if method == "ewc" else None)
    old, new = [accuracy(w, t) for t in tests]
    return {"seed": seed, "method": method, "before": before, "old": old, "new": new,
            "average": (old+new)/2, "forgetting": before-old,
            "second_stage_updates": len(data)*EPOCHS,
            "replay_examples": 2*REPLAY_PER_CLASS if method == "replay" else 0}


def experiment():
    rows = [run(seed, method) for seed in SEEDS for method in METHODS]
    summary = {}
    for method in METHODS:
        group = [r for r in rows if r["method"] == method]
        summary[method] = {key: {"mean": statistics.mean(r[key] for r in group),
                                "sd": statistics.stdev(r[key] for r in group)}
                           for key in ("average", "forgetting", "old", "new")}
    return {"rows": rows, "summary": summary, "epochs": EPOCHS,
            "replay_examples_per_class": REPLAY_PER_CLASS}


if __name__ == "__main__":
    print(json.dumps(experiment(), indent=2))

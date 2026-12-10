"""Reproducible M/M/1 verification; not empirical validation."""
import json
import math
import random
import statistics


def simulate(arrival, service, seed, horizon=100000, warmup=10000):
    if not (0 < arrival < service and 0 <= warmup < horizon):
        raise ValueError("Require stable positive rates and valid observation interval")
    rng = random.Random(seed)
    t, n, area, busy = 0.0, 0, 0.0, 0.0
    arrivals = departures = 0
    a, d = rng.expovariate(arrival), math.inf
    while t < horizon:
        end = min(a, d, horizon)
        dt = max(0.0, end - max(t, warmup))
        area += n * dt
        busy += (n > 0) * dt
        t = end
        if t == horizon:
            break
        if a <= d:
            n += 1
            arrivals += 1
            a = t + rng.expovariate(arrival)
            if n == 1:
                d = t + rng.expovariate(service)
        else:
            n -= 1
            departures += 1
            d = t + rng.expovariate(service) if n else math.inf
        assert n >= 0
    assert arrivals - departures == n
    return {"mean_n": area / (horizon-warmup), "utilization": busy / (horizon-warmup),
            "arrivals": arrivals, "departures": departures, "final_n": n}


def experiment():
    results = []
    for arrival in (0.2, 0.5, 0.8):
        runs = [simulate(arrival, 1.0, seed) for seed in range(10)]
        metrics = {}
        for name, expected, tolerance in (("mean_n", arrival/(1-arrival), 0.10),
                                          ("utilization", arrival, 0.03)):
            values = [r[name] for r in runs]
            mean = statistics.mean(values)
            half = 2.262 * statistics.stdev(values) / math.sqrt(len(values))
            metrics[name] = {"expected": expected, "mean": mean,
                             "ci95": [mean-half, mean+half],
                             "relative_error": abs(mean-expected)/expected,
                             "tolerance": tolerance,
                             "passed": abs(mean-expected)/expected <= tolerance}
        results.append({"arrival": arrival, "service": 1.0, "metrics": metrics, "runs": runs})
    return {"seeds": list(range(10)), "horizon": 100000, "warmup": 10000,
            "results": results, "passed": all(m["passed"] for r in results for m in r["metrics"].values())}


if __name__ == "__main__":
    report = experiment()
    print(json.dumps(report, indent=2))
    raise SystemExit(0 if report["passed"] else 1)

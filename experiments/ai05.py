"""Synthetic agent tool reliability under ambiguous write failures."""
import json
import random

POLICIES = ("direct", "retry", "verify")
BUDGET = 5


def run(seed, policy):
    if policy not in POLICIES:
        raise ValueError("Unknown policy")
    rng = random.Random(seed)
    state = calls = writes = failures = 0
    trace = []
    while calls < BUDGET:
        calls += 1
        writes += 1
        event = rng.choice(("ok", "before", "after"))
        if event != "before":
            state += 1
        if event != "ok":
            failures += 1
        trace.append({"tool": "increment", "event": event, "state": state})
        if event == "ok" or policy == "direct":
            break
        if policy == "verify" and calls < BUDGET:
            calls += 1
            trace.append({"tool": "read", "state": state})
            if state == 1:
                break
        elif policy == "verify":
            break
    return {"seed": seed, "policy": policy, "completed": state == 1,
            "duplicate": state > 1, "state": state, "calls": calls,
            "writes": writes, "failures": failures, "budget_exhausted": calls == BUDGET,
            "trace": trace}


def experiment():
    rows = [run(seed, policy) for seed in range(300) for policy in POLICIES]
    summary = {}
    for policy in POLICIES:
        group = [r for r in rows if r["policy"] == policy]
        summary[policy] = {k: sum(r[k] for r in group)/len(group)
                           for k in ("completed", "duplicate", "calls", "budget_exhausted")}
    return {"budget": BUDGET, "summary": summary, "rows": rows}


if __name__ == "__main__":
    print(json.dumps(experiment(), indent=2))

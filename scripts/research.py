"""Validate evidence metadata and export explicitly assessed research."""
import json
import sys
from datetime import date
from pathlib import Path
from urllib.parse import urlparse

WEIGHTS = {"impact": 4, "feasibility": 3, "cost": 2, "neglectedness": 1}


def validate(registry, research):
    ids = {p["id"] for f in registry["fields"] for p in f["problems"]}
    evidence = {}
    errors = []
    for e in research["evidence"]:
        eid = e["id"]
        if not isinstance(eid, str) or not eid.strip() or eid in evidence:
            errors.append("Invalid or duplicate evidence ID")
        evidence[eid] = e
        if e["problem_id"] not in ids:
            errors.append(f"{eid}: unknown problem")
        for key in ("claim", "locator", "kind", "limitations"):
            if not isinstance(e[key], str) or not e[key].strip():
                errors.append(f"{eid}: empty {key}")
        url = urlparse(e["source"])
        if url.scheme != "https" or not url.hostname:
            errors.append(f"{eid}: invalid source")
        try:
            if date.fromisoformat(e["published"]) > date.fromisoformat(e["accessed"]):
                errors.append(f"{eid}: publication after access")
        except ValueError:
            errors.append(f"{eid}: invalid date")

    def references(row, allowed):
        refs = row["evidence_ids"]
        return isinstance(refs, list) and bool(refs) and all(
            ref in evidence and evidence[ref]["problem_id"] in allowed for ref in refs
        )

    scored = set()
    for s in research["scores"]:
        pid = s["problem_id"]
        if pid not in ids or pid in scored:
            errors.append(f"{pid}: invalid or duplicate score")
        scored.add(pid)
        dimensions = s["dimensions"]
        if set(dimensions) != set(WEIGHTS):
            errors.append(f"{pid}: incorrect dimensions")
        for k, item in dimensions.items():
            if type(item["value"]) is not int or not 1 <= item["value"] <= 5:
                errors.append(f"{pid}: invalid {k} value")
            if not item["rationale"].strip() or not references(item, {pid}):
                errors.append(f"{pid}: unsupported {k}")
        if type(s["blocked"]) is not bool:
            errors.append(f"{pid}: blocked must be boolean")
        if s["blocked"] and not s["blocker"].strip():
            errors.append(f"{pid}: missing blocker")

    edges = set()
    prerequisites = {pid: set() for pid in ids}
    for e in research["edges"]:
        a, b, relation = e["source"], e["target"], e["relation"]
        key = (a, b, relation)
        if a not in ids or b not in ids or a == b or key in edges:
            errors.append(f"Invalid or duplicate edge: {key}")
            continue
        edges.add(key)
        if relation not in {"requires", "enables", "related"} or (relation == "related" and a >= b):
            errors.append(f"Invalid relation: {key}")
        if not e["rationale"].strip() or not references(e, {a, b}):
            errors.append(f"Unsupported edge: {key}")
        if relation == "requires":
            prerequisites[a].add(b)
    ready = [p for p in prerequisites if not prerequisites[p]]
    while ready:
        node = ready.pop()
        del prerequisites[node]
        for p, deps in prerequisites.items():
            if node in deps:
                deps.remove(node)
                if not deps:
                    ready.append(p)
    if prerequisites:
        errors.append("Cycle in prerequisite graph")
    return errors


def rank(research):
    rows = []
    for s in research["scores"]:
        if s["blocked"]:
            continue
        values = {k: s["dimensions"][k]["value"] for k in WEIGHTS}
        rows.append({"problem_id": s["problem_id"], "dimensions": values,
                     "weighted": sum(values[k]*w for k, w in WEIGHTS.items()) / 10,
                     "equal_weight": sum(values.values()) / 4})
    return sorted(rows, key=lambda r: (-r["weighted"], r["problem_id"]))


def graph(research):
    lines = ["digraph problems {"]
    for e in sorted(research["edges"], key=lambda x: (x["source"], x["target"], x["relation"])):
        a, b, rel = (json.dumps(e[k]) for k in ("source", "target", "relation"))
        lines.append(f"  {a} -> {b} [label={rel}];")
    return "\n".join(lines + ["}"])


def main():
    root = Path(__file__).resolve().parents[1]
    command = sys.argv[1:] or ["validate"]
    if command not in (["validate"], ["rank"], ["graph"]):
        print("Usage: research.py [validate|rank|graph]", file=sys.stderr)
        return 2
    try:
        registry = json.loads((root / "data/problems.json").read_text())
        research = json.loads((root / "data/research.json").read_text())
        errors = validate(registry, research)
        if errors:
            print("\n".join(errors), file=sys.stderr)
            return 1
        if command == ["rank"]:
            print(json.dumps(rank(research), indent=2))
        elif command == ["graph"]:
            print(graph(research))
        else:
            print("Research metadata valid; scientific support requires manual review.")
    except (OSError, ValueError, KeyError, TypeError, AttributeError) as exc:
        print(str(exc), file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())

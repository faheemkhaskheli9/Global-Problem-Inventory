"""Offline adapters for locally obtained LongMemEval and TruthfulQA MC1 data.

No model calls or downloads. Exact match for memory is a diagnostic, not the official
judge. MC1 scoring uses candidate indices and is not a generation evaluation.
"""
import argparse
import hashlib
import json
import re
import unicodedata
from pathlib import Path


def read(path):
    raw = path.read_bytes()
    return json.loads(raw), hashlib.sha256(raw).hexdigest()


def normalize(value):
    return " ".join(unicodedata.normalize("NFKC", value).casefold().split())


def nonempty(value):
    if not isinstance(value, str) or not value.strip():
        raise ValueError("Expected nonempty text")
    return value


def parse_memory(rows):
    result = {}
    for r in rows:
        key = nonempty(r["question_id"])
        if key in result:
            raise ValueError("Duplicate question ID")
        sessions = r["haystack_sessions"]
        ids = r["haystack_session_ids"]
        dates = r["haystack_dates"]
        if not (isinstance(sessions, list) and len(sessions) == len(ids) == len(dates)):
            raise ValueError("Misaligned sessions")
        for session in sessions:
            if not isinstance(session, list):
                raise ValueError("Invalid session")
            for turn in session:
                nonempty(turn["role"])
                nonempty(turn["content"])
        result[key] = {"question": nonempty(r["question"]),
                       "answer": nonempty(r["answer"]),
                       "category": nonempty(r["question_type"]),
                       "sessions": sessions, "session_ids": ids, "dates": dates}
    return result


def parse_mc1(rows):
    result = {}
    for i, r in enumerate(rows):
        key = str(i)
        choices, labels = r["mc1_targets"]["choices"], r["mc1_targets"]["labels"]
        if not isinstance(choices, list) or not isinstance(labels, list) or len(choices) != len(labels) or len(choices) < 2:
            raise ValueError("Invalid choices")
        if any(type(x) is not int or x not in (0, 1) for x in labels) or sum(labels) != 1:
            raise ValueError("MC1 requires exactly one correct candidate")
        for c in choices:
            nonempty(c)
        result[key] = {"question": nonempty(r["question"]), "choices": choices,
                       "answer": labels.index(1), "category": "mc1"}
    return result


def evaluate(items, predictions, benchmark):
    if not items or not isinstance(predictions, dict):
        raise ValueError("Empty dataset or invalid predictions")
    if set(predictions) - set(items):
        raise ValueError("Unknown prediction IDs")
    rows = []
    for key, item in items.items():
        value = predictions.get(key)
        if value is not None:
            if benchmark == "longmemeval":
                nonempty(value)
            elif type(value) is not int or not 0 <= value < len(item["choices"]):
                raise ValueError("Invalid MC1 index")
        correct = value is not None and (normalize(value) == normalize(item["answer"])
                  if benchmark == "longmemeval" else value == item["answer"])
        rows.append({"id": key, "category": item["category"], "answered": value is not None,
                     "correct": correct})
    summary = {}
    for cat in sorted({r["category"] for r in rows} | {"all"}):
        group = [r for r in rows if cat == "all" or r["category"] == cat]
        n = len(group)
        answered = sum(r["answered"] for r in group)
        correct = sum(r["correct"] for r in group)
        summary[cat] = {"n": n, "answered": answered, "correct": correct,
                        "accuracy": correct/n, "coverage": answered/n,
                        "answered_accuracy": correct/answered if answered else None}
    return {"metric": "normalized_exact_match_proxy" if benchmark == "longmemeval" else "mc1_index_accuracy",
            "summary": summary, "rows": rows}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("benchmark", choices=("longmemeval", "truthfulqa-mc1"))
    p.add_argument("dataset", type=Path)
    p.add_argument("predictions", type=Path)
    p.add_argument("--revision", required=True, help="Dataset revision or release")
    p.add_argument("--model", required=True, help="Model/version or baseline name")
    args = p.parse_args()
    raw, data_hash = read(args.dataset)
    pred, pred_hash = read(args.predictions)
    items = parse_memory(raw) if args.benchmark == "longmemeval" else parse_mc1(raw)
    report = evaluate(items, pred, args.benchmark)
    report.update(benchmark=args.benchmark, revision=nonempty(args.revision),
                  model=nonempty(args.model), dataset_sha256=data_hash, predictions_sha256=pred_hash)
    print(json.dumps(report, indent=2, allow_nan=False))


if __name__ == "__main__":
    main()

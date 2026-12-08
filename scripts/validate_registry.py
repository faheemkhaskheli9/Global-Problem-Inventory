"""Validate registry and its Markdown mirrors using only the standard library."""
import json
import re
import sys
from pathlib import Path


def validate(root):
    errors = []
    data = json.loads((root / "data/problems.json").read_text(encoding="utf-8"))
    fields = data["fields"]
    codes, ids, expected = set(), set(), set()
    if not fields:
        errors.append("Empty registry")
    for field in fields:
        code, name = field["code"], field["name"]
        if not re.fullmatch(r"[A-Z]{2,8}", code) or code in codes:
            errors.append(f"Invalid or duplicate field: {code}")
            continue
        codes.add(code)
        directory = root / "fields" / code
        index = directory / "README.md"
        index_text = index.read_text(encoding="utf-8") if index.is_file() else ""
        if not index_text.startswith(f"# {name}\n"):
            errors.append(f"Invalid field index: {code}")
        rows = []
        for p in field["problems"]:
            pid, title = p["id"], p["title"]
            if not re.fullmatch(re.escape(code) + r"-[0-9]{2,}", pid) or pid in ids:
                errors.append(f"Invalid or duplicate ID: {pid}")
                continue
            ids.add(pid)
            if not title.strip() or p["priority"] not in {"P0", "P1", "P2"} or p["status"] not in {"unvalidated", "validated", "in_review"}:
                errors.append(f"Invalid metadata: {pid}")
            path = directory / f"{pid}.md"
            expected.add(path)
            rows.append(f"| [{pid}]({pid}.md) | {title} | {p['priority']} |")
            if not path.is_file():
                errors.append(f"Missing record: {pid}")
                continue
            lines = path.read_text(encoding="utf-8").splitlines()
            for line in [f"# {pid}: {title}", f"- Field: {name}", f"- Priority: {p['priority']}", f"- Status: {p['status']}", "## Problem definition", "## Evidence and existing approaches", "## Research gap and dependencies", "## Proposed contribution", "## Evaluation"]:
                if line not in lines:
                    errors.append(f"{pid}: missing {line}")
        actual_rows = [line for line in index_text.splitlines() if line.startswith("| [")]
        if actual_rows != rows:
            errors.append(f"Index mismatch: {code}")
    actual = {p for p in (root / "fields").glob("*/*.md") if p.name != "README.md"}
    for path in sorted(actual - expected):
        errors.append(f"Unexpected record: {path.relative_to(root)}")
    return errors


def main():
    try:
        errors = validate(Path(__file__).resolve().parents[1])
    except (OSError, ValueError, KeyError, TypeError) as exc:
        errors = [str(exc)]
    if errors:
        print("\n".join(errors), file=sys.stderr)
        return 1
    print("Registry validation passed")
    return 0


if __name__ == "__main__":
    sys.exit(main())

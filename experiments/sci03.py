"""Audit a trusted local experiment; never execute commands from a manifest."""
import hashlib
import json
import math
import platform
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "experiments/sim14.py"


def compare(report, expected):
    actual = {str(row["arrival"]): row["metrics"] for row in report["results"]}
    if set(actual) != set(expected):
        return False
    return all(
        math.isfinite(actual[rate][metric]["mean"])
        and abs(actual[rate][metric]["mean"] - value) <= 0.000005
        for rate, metrics in expected.items() for metric, value in metrics.items()
    )


def audit(repetitions=3):
    if not 2 <= repetitions <= 10:
        raise ValueError("Use 2–10 repetitions")
    expected = json.loads((ROOT / "experiments/sim14_reference.json").read_text())
    runs = []
    for _ in range(repetitions):
        try:
            proc = subprocess.run([sys.executable, "-I", str(SCRIPT)],
                                  cwd=ROOT, capture_output=True, text=True, timeout=60)
            if proc.returncode:
                runs.append({"status": "execution_failed", "returncode": proc.returncode})
                continue
            report = json.loads(proc.stdout)
            runs.append({"status": "ok", "sha256": hashlib.sha256(proc.stdout.encode()).hexdigest(),
                         "matches_reference": compare(report, expected),
                         "analytical_pass": report["passed"],
                         "metrics": [{"arrival": r["arrival"], "metrics": r["metrics"]} for r in report["results"]]})
        except subprocess.TimeoutExpired:
            runs.append({"status": "timeout"})
        except (ValueError, KeyError, TypeError) as exc:
            runs.append({"status": "invalid_output", "error": str(exc)})
    successful = all(r["status"] == "ok" for r in runs)
    return {"python": platform.python_version(), "platform": platform.platform(),
            "source_sha256": hashlib.sha256(SCRIPT.read_bytes()).hexdigest(),
            "runs": runs, "repeatable": successful and len({r["sha256"] for r in runs}) == 1,
            "matches_reference": successful and all(r["matches_reference"] for r in runs),
            "analytical_pass": successful and all(r["analytical_pass"] for r in runs)}


if __name__ == "__main__":
    print(json.dumps(audit(), indent=2, allow_nan=False))

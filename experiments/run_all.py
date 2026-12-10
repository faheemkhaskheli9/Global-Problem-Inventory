"""Run only the eight trusted repository pilots; retain raw outputs and provenance."""
import argparse
import hashlib
import json
import platform
import subprocess
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PILOTS = {"SIM-14":"sim14", "SCI-03":"sci03", "AI-03":"ai03", "AI-04":"ai04",
          "AI-02":"ai02", "AI-05":"ai05", "AI-19":"ai19", "CMP-05":"cmp05"}


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def git(*args):
    try:
        return subprocess.check_output(["git", *args], cwd=ROOT, text=True, timeout=10).strip()
    except (OSError, subprocess.SubprocessError):
        return None


def run_one(pid, out, timeout=120):
    script = ROOT / "experiments" / (PILOTS[pid]+".py")
    start = time.monotonic()
    status = "ok"
    try:
        p = subprocess.run([sys.executable, "-I", str(script)], cwd=ROOT,
                           capture_output=True, timeout=timeout)
        stdout, stderr = p.stdout, p.stderr
        status = "ok" if p.returncode == 0 else "execution_failed"
        rc = p.returncode
    except subprocess.TimeoutExpired as exc:
        stdout, stderr = exc.stdout or b"", exc.stderr or b""
        status, rc = "timeout", None
    raw = out / (pid+".json")
    raw.write_bytes(stdout)
    log = out / (pid+".stderr")
    log.write_bytes(stderr)
    assessment = "not_evaluated"
    if status == "ok":
        try:
            report = json.loads(stdout)
            if not isinstance(report, dict):
                raise ValueError("Expected JSON object")
            if pid == "SIM-14":
                assessment = "pass" if report["passed"] is True else "fail"
            elif pid == "SCI-03":
                assessment = "pass" if all(report[k] is True for k in
                    ("repeatable","matches_reference","analytical_pass")) else "fail"
            else:
                assessment = "descriptive_only"
        except (ValueError, KeyError, TypeError):
            status = "invalid_output"
    return {"problem_id":pid,"status":status,"assessment":assessment,"returncode":rc,
            "seconds":time.monotonic()-start,"source_sha256":digest(script),
            "output":raw.name,"output_sha256":digest(raw),
            "stderr":log.name,"stderr_sha256":digest(log)}


def run(out, selected, timeout=120):
    out.mkdir(parents=True, exist_ok=False)
    commit = git("rev-parse","HEAD")
    dirty = git("status","--porcelain","--untracked-files=no")
    manifest = {"schema_version":"1","started_utc":datetime.now(timezone.utc).isoformat(),
                "commit":commit,"tracked_changes":None if dirty is None else bool(dirty),
                "python":sys.version,"platform":platform.platform(),
                "runner_sha256":digest(Path(__file__)),
                "inputs":{"sim14_reference.json":digest(ROOT/"experiments/sim14_reference.json")},
                "runs":[]}
    for pid in selected:
        manifest["runs"].append(run_one(pid,out,timeout))
        (out/"manifest.json").write_text(json.dumps(manifest,indent=2)+"\n")
    return manifest


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--output",type=Path,required=True)
    p.add_argument("--only",choices=PILOTS,nargs="+")
    p.add_argument("--timeout",type=int,default=120)
    args=p.parse_args()
    if args.timeout < 1 or args.only and len(set(args.only)) != len(args.only):
        p.error("Positive timeout and unique pilot IDs required")
    m=run(args.output,args.only or list(PILOTS),args.timeout)
    for r in m["runs"]:
        print(r["problem_id"],r["status"],r["assessment"])
    return int(any(r["status"]!="ok" or r["assessment"]=="fail" for r in m["runs"]))


if __name__=="__main__":
    sys.exit(main())

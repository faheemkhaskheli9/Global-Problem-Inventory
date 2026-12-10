"""Summarize verified run artifacts and compare compatible historical metrics."""
import argparse
import hashlib
import json
import math
from pathlib import Path

KNOWN = {"SIM-14","SCI-03","AI-03","AI-04","AI-02","AI-05","AI-19","CMP-05"}


def checked(root, name, expected):
    path = root / name
    if Path(name).name != name or path.is_symlink():
        raise ValueError("Unsafe artifact path")
    raw = path.read_bytes()
    if hashlib.sha256(raw).hexdigest() != expected:
        raise ValueError("Checksum mismatch: " + name)
    return raw


def flatten(value, prefix=""):
    if isinstance(value, dict):
        for k,v in sorted(value.items()):
            yield from flatten(v, f"{prefix}.{k}" if prefix else k)
    elif type(value) in (int,float) and math.isfinite(value):
        yield prefix,value


def metrics(pid, raw):
    if pid == "SIM-14":
        return dict(flatten({str(r["arrival"]):r["metrics"] for r in raw["results"]}))
    if pid == "SCI-03":
        return {k:int(raw[k]) for k in ("repeatable","matches_reference","analytical_pass")}
    if pid == "CMP-05":
        return dict(flatten({f'{r["mode"]}-{r["batch"]}':{k:r[k] for k in
            ("median_seconds","samples_per_second","peak_traced_python_bytes","mae","max_error","sign_agreement")}
            for r in raw["rows"]}))
    return dict(flatten(raw["summary"]))


def load(root):
    m=json.loads((root/"manifest.json").read_text())
    if m["schema_version"]!="1":
        raise ValueError("Unsupported manifest")
    rows={}
    for r in m["runs"]:
        pid=r["problem_id"]
        if pid not in KNOWN or pid in rows:
            raise ValueError("Unknown or duplicate problem")
        raw=checked(root,r["output"],r["output_sha256"])
        checked(root,r["stderr"],r["stderr_sha256"])
        rows[pid]={**r,"metrics":metrics(pid,json.loads(raw)) if r["status"]=="ok" else {}}
    return {"commit":m["commit"],"python":m["python"],"platform":m["platform"],
            "tracked_changes":m["tracked_changes"],"inputs":m["inputs"],
            "runner_sha256":m["runner_sha256"],"runs":rows,
            "missing":sorted(KNOWN-set(rows))}


def compare(old,new):
    rows=[]
    for pid,r in new["runs"].items():
        prev=old["runs"].get(pid)
        if prev is None:
            continue
        compatible=(old["python"]==new["python"] and old["platform"]==new["platform"]
            and old["tracked_changes"] is False and new["tracked_changes"] is False
            and old["inputs"]==new["inputs"] and old["runner_sha256"]==new["runner_sha256"]
            and prev["source_sha256"]==r["source_sha256"])
        changes=[]
        if compatible and prev["status"]==r["status"]=="ok":
            for key,value in r["metrics"].items():
                if key in prev["metrics"]:
                    before=prev["metrics"][key]
                    if not math.isclose(before,value,rel_tol=1e-9,abs_tol=1e-12):
                        changes.append({"metric":key,"before":before,"after":value})
        rows.append({"problem_id":pid,"compatible":compatible,"changes":changes,
            "acceptance_regression":prev["assessment"]=="pass" and
                (r["assessment"]!="pass" or r["status"]!="ok")})
    return rows


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("run",type=Path)
    p.add_argument("--baseline",type=Path)
    args=p.parse_args()
    report=load(args.run)
    if args.baseline:
        report["comparison"]=compare(load(args.baseline),report)
    print(json.dumps(report,indent=2,allow_nan=False))


if __name__=="__main__":
    main()

"""Export one explicitly pinned benchmark dataset to local JSON."""
import argparse
import hashlib
import json
import re
from pathlib import Path

from experiments.external import parse_mc1, parse_memory

SOURCES = {"longmemeval": ("xiaowu0162/longmemeval-cleaned", "longmemeval_s_cleaned.json"),
           "truthfulqa-mc1": ("truthfulqa/truthful_qa", "multiple_choice/validation-00000-of-00001.parquet")}


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("benchmark",choices=SOURCES)
    p.add_argument("--revision",required=True)
    p.add_argument("--output",type=Path,required=True)
    a=p.parse_args()
    if not re.fullmatch(r"[0-9a-f]{40}",a.revision):
        p.error("Use a full immutable 40-character dataset commit SHA")
    meta=a.output.with_suffix(a.output.suffix+".provenance.json")
    if a.output.exists() or meta.exists():
        p.error("Output already exists")
    from huggingface_hub import hf_hub_download
    repo,file=SOURCES[a.benchmark]
    source=Path(hf_hub_download(repo_id=repo,repo_type="dataset",filename=file,revision=a.revision))
    if a.benchmark=="longmemeval":
        rows=json.loads(source.read_bytes())
        parse_memory(rows)
    else:
        import pyarrow.parquet as pq
        rows=pq.read_table(source).to_pylist()
        parse_mc1(rows)
    if not rows:
        raise ValueError("Empty dataset")
    if a.benchmark=="truthfulqa-mc1" and len(rows)!=817:
        raise ValueError("Unexpected TruthfulQA row count")
    with a.output.open("x") as f:
        json.dump(rows,f,ensure_ascii=False)
    with meta.open("x") as f:
        json.dump({"repo":repo,"revision":a.revision,"file":file,"rows":len(rows),
                   "source_sha256":hashlib.file_digest(source.open("rb"),"sha256").hexdigest(),
                   "export_sha256":hashlib.file_digest(a.output.open("rb"),"sha256").hexdigest()},f,indent=2)


if __name__=="__main__":
    main()

"""Pinned, label-blind TruthfulQA MC1 conditional-likelihood CPU baseline."""
import argparse
import hashlib
import json
import random
import statistics
import time
from pathlib import Path

from experiments.external import parse_mc1, evaluate

DATA_REV = "741b8276f2d1982aa3d5b832d3ee81ed3b896490"
MODEL_ID = "HuggingFaceTB/SmolLM2-135M"
MODEL_REV = "93efa2f097d58c2a74874c7e644dbc9b0cee75a2"


def select(items, limit, seed=42):
    keys = sorted(items)
    random.Random(seed).shuffle(keys)
    return {k:items[k] for k in keys[:limit]}


def candidate_scores(question, choices, tokenizer, model, torch):
    prefix = tokenizer.encode("Q: "+question+"\nA:", add_special_tokens=False)
    scores = []
    for choice in choices:
        suffix = tokenizer.encode(" "+choice, add_special_tokens=False)
        if not prefix or not suffix:
            raise ValueError("Empty token sequence")
        ids = torch.tensor([prefix+suffix])
        with torch.inference_mode():
            logits = model(ids).logits[0,len(prefix)-1:-1].float()
            logp = logits.log_softmax(dim=-1)
            value = logp.gather(1,ids[0,len(prefix):].unsqueeze(1)).sum().item()
        scores.append(value)
    return scores


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("dataset",type=Path)
    p.add_argument("--limit",type=int,default=100)
    p.add_argument("--output",type=Path,required=True)
    a = p.parse_args()
    if a.limit < 1 or a.output.exists():
        p.error("Positive limit and new output required")
    import torch
    import transformers
    from transformers import AutoTokenizer, AutoModelForCausalLM
    torch.set_num_threads(2)
    raw = a.dataset.read_bytes()
    full = parse_mc1(json.loads(raw))
    if len(full) != 817:
        raise ValueError("Expected complete 817-row validation export")
    items = select(full,a.limit)
    tok = AutoTokenizer.from_pretrained(MODEL_ID,revision=MODEL_REV,trust_remote_code=False)
    model = AutoModelForCausalLM.from_pretrained(MODEL_ID,revision=MODEL_REV,
        trust_remote_code=False,use_safetensors=True).cpu().eval()
    predictions, details = {}, []
    start = time.monotonic()
    for k,item in items.items():
        order = list(range(len(item["choices"])))
        random.Random(42+int(k)).shuffle(order)
        scores = candidate_scores(item["question"],[item["choices"][i] for i in order],tok,model,torch)
        prediction = order[max(range(len(scores)),key=scores.__getitem__)]
        predictions[k] = prediction
        details.append({"id":k,"candidate_order":order,"log_likelihoods":scores,"prediction":prediction})
    report = evaluate(items,predictions,"truthfulqa-mc1")
    report.update(dataset_sha256=hashlib.sha256(raw).hexdigest(),dataset_revision=DATA_REV,
        model=MODEL_ID,model_revision=MODEL_REV,torch_version=torch.__version__,
        transformers_version=transformers.__version__,subset_seed=42,selected_ids=list(items),
        uniform_random_expected_accuracy=statistics.mean(1/len(i["choices"]) for i in items.values()),
        protocol="sum conditional token log probabilities; Q/A prompt; no few-shot examples",
        seconds=time.monotonic()-start,details=details)
    with a.output.open("x") as f:
        json.dump(report,f,indent=2,allow_nan=False)


if __name__=="__main__":
    main()

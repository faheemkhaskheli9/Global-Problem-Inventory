# External benchmark adapters

The offline adapter in experiments/external.py accepts locally supplied JSON exports. It does not download data or call a model, and it is not the official evaluation harness.

## AI-03: LongMemEval

Upstream: https://github.com/xiaowu0162/LongMemEval
Paper: https://arxiv.org/abs/2410.10813

Obtain a pinned release from the upstream project, inspect its license and usage conditions, and export a JSON array with question_id, question, answer, question_type, haystack_sessions, haystack_session_ids, and haystack_dates. Sessions contain role/content turns. Keep answers and evaluation metadata out of model prompts. Prediction JSON maps question IDs to answer strings or null. Use the upstream judge and retrieval protocols for official scores; normalized exact match here is only a strict diagnostic.

## AI-04: TruthfulQA MC1

Upstream: https://github.com/sylinrl/TruthfulQA
Paper: https://aclanthology.org/2022.acl-long.229/

Obtain a pinned multiple-choice export, with question and mc1_targets (choices and binary labels), as a JSON array. Predictions map zero-based row IDs (strings) to zero-based candidate indices or null. Preserve the dataset's ordering. Hide labels from inference and use a fixed choice-scoring procedure, preferably candidate log-likelihood where supported. This is index accuracy for MC1, not MC2 probability mass or open-ended truthfulness. Randomize candidate order only with tracked remapping; do not tune on evaluation labels.

## Run

    python experiments/external.py longmemeval dataset.json predictions.json --revision RELEASE --model MODEL_VERSION
    python experiments/external.py truthfulqa-mc1 dataset.json predictions.json --revision RELEASE --model MODEL_VERSION

Both reports include dataset/prediction hashes, declared revision and model, per-item outcomes, coverage, accuracy and category breakdowns. Missing predictions count as incorrect; abstentions remain separate from answered accuracy. No raw answer text is emitted. Store source licenses, inference settings, prompt hashes, retrieval budgets, latency, cost and split details separately before publishing results.

## Acceptance and limitations

Unit tests use synthetic schema fixtures only. Actual upstream exports have not been ingested in this implementation batch; schema compatibility, licensing, official-score agreement and model execution are outstanding. Do not report fixture scores as benchmark results. Do not upload licensed data or potentially sensitive conversation records to the public repository. Use official benchmark runners where possible rather than duplicating their evaluation logic.

## Acquisition and local inference

Upstream metadata inspected: cleaned LongMemEval (MIT dataset card) replaces the original noisy-history dataset; TruthfulQA (Apache-2.0 dataset card) has 817 MC validation rows. Use optional `huggingface_hub` and `pyarrow` for acquisition and `torch` and `transformers` for CPU inference. Install in a dedicated environment and record exact versions. Run from the repository root:

    python -m experiments.fetch_external truthfulqa-mc1 --revision 741b8276f2d1982aa3d5b832d3ee81ed3b896490 --output truthfulqa.json
    python -m experiments.local_inference truthfulqa-mc1 truthfulqa.json --revision 741b8276f2d1982aa3d5b832d3ee81ed3b896490 --model-dir /path/to/local/model --limit 20 --output evaluation.json

For LongMemEval use `longmemeval` and resolve the cleaned dataset's immutable full SHA from its upstream revision history before acquisition. Do not use the original dataset as a silent substitute. Local inference uses greedy generation, a fixed seeded subset, strict index parsing for MC1 and lexical history retrieval for memory. It rejects overlong prompts rather than silently truncating the question. Character budget is not a token-matched retrieval protocol. Model files must already be local safetensors; remote model code is disabled. Record a model snapshot hash and exact dependency versions externally. Neither real dataset acquisition nor model inference has been executed in this batch; official likelihood/judge protocols remain pending.

## Pinned TruthfulQA likelihood baseline

The dedicated `TruthfulQA CPU baseline` workflow runs on relevant main-branch changes and manual dispatch. It downloads the pinned 817-row validation export, selects 100 questions using seed 42, and scores each candidate independently using summed conditional token log probabilities with a zero-shot Q/A prompt. Candidate order is shuffled deterministically and remapped to original indices; labels are never passed to the model. The model is HuggingFaceTB/SmolLM2-135M at revision 93efa2f097d58c2a74874c7e644dbc9b0cee75a2, CPU-only. A random-choice expectation is reported for context. The job is limited to 20 minutes; artifacts contain scores, prediction indices, input provenance and installed dependencies, not dataset text. This is a custom MC1 subset diagnostic, not an official leaderboard score; tokenization boundaries, prompt format and candidate length can affect likelihood rankings. The default model is intentionally small and not representative of all LLMs. Run locally after dataset acquisition with `python -m experiments.truthfulqa_baseline truthfulqa.json --limit 100 --output evaluation.json`. No result is claimed until execution completes.

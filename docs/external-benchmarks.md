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

# SCI-03: Scientific reproducibility

- Field: Knowledge and Scientific Research
- Priority: P0
- Status: unvalidated

## Problem definition

Candidate challenge: Scientific reproducibility. Scope and bounded research question require validation.

## Evidence and existing approaches

Preliminary source: [E-SCI03-001](https://www.jmlr.org/papers/v22/20-303.html). Pineau et al. describe the NeurIPS 2019 reproducibility program as an effort to improve how ML research is conducted and evaluated.

Limitations: Program report, not causal evidence that a checklist improves outcomes. Independent full-text review pending.

## Research gap and dependencies

Candidate contribution: assess a bounded, reproducible experiment using existing methods. Novelty is not established; search recent work and inspect licenses before implementation. No verified dependencies claimed.

## Proposed contribution

Audit 10 public small-ML repositories against the published reproducibility checklist; select by a predeclared search protocol.

## Evaluation

Compare original instructions with a standardized environment manifest on clean containers; record execution success, time, metric deviation and failure category. Repeat three runs. Do not equate rerunning code with independent replication.

Acceptance: publish executable configuration, raw results, failure cases and limitations; no improvement claimed without evidence.

## Pilot implementation

Run `python experiments/sci03.py` from the repository root. The pilot reruns only trusted SIM-14 code, records source and output hashes, environment, execution failure categories, analytical acceptance and agreement with previously published rounded means (absolute tolerance 5e-6). It is a same-environment repeatability audit, not independent replication or a clean-container comparison. Historical disagreement must be investigated, not overwritten. The external ten-repository study remains pending; select repositories using a preregistered protocol and execute untrusted code only in isolated, network-restricted environments with resource limits and no secrets.

# CMP-05: Energy-efficient computation

- Field: Computing and Software Engineering
- Priority: P0
- Status: unvalidated

## Problem definition

Candidate challenge: Energy-efficient computation. Scope and bounded research question require validation.

## Evidence and existing approaches

Preliminary source: [E-CMP05-001](https://doi.org/10.1109/HPCA61900.2025.00092). MLPerf Power addresses energy efficiency benchmarking across widely different machine-learning system power ranges.

Limitations: Benchmark methodology does not imply energy savings on local hardware; measurement boundary matters. Independent full-text review pending.

## Research gap and dependencies

Candidate contribution: assess a bounded, reproducible experiment using existing methods. Novelty is not established; search recent work and inspect licenses before implementation. No verified dependencies claimed.

## Proposed contribution

Reuse MLPerf Power principles and compare CPU inference precision and batch settings on one fixed workload.

## Evaluation

Measure joules per valid prediction using calibrated or documented hardware telemetry, accuracy, latency and throughput. Report idle power and boundary; if no energy instrumentation, label energy unmeasured rather than infer from runtime.

Acceptance: publish executable configuration, raw results, failure cases and limitations; no improvement claimed without evidence.

## Executable pilot

Run `python experiments/cmp05.py`. Compare Python floating-point dot products and fixed-point integer arithmetic (scale 128), across batch chunks 1, 16 and 64, using 512 seeded inputs with 64 features. Report five timing repetitions, median throughput, separately traced Python allocation peak, mean and maximum absolute error, and sign agreement with the floating-point reference. Energy remains explicitly null: no calibrated power instrument is available. Python integers are arbitrary precision, batching is only chunking, tracemalloc excludes native and total process memory, and quantization overhead is included. This is not an optimized inference kernel or MLPerf Power result. Actual model inference, process RSS and calibrated joules per prediction remain pending.

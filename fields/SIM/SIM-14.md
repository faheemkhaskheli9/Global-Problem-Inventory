# SIM-14: Simulation validation against real-world data

- Field: Human Civilization Simulation
- Priority: P0
- Status: unvalidated

## Problem definition

Candidate challenge: Simulation validation against real-world data. Scope and bounded research question require validation.

## Evidence and existing approaches

Preliminary source: [E-SIM14-001](https://doi.org/10.1057/jos.2012.20). Sargent describes multiple approaches and techniques for simulation verification and validation.

Limitations: General methodology is not validation of any particular model; publisher full text not checked. Independent full-text review pending.

## Research gap and dependencies

Candidate contribution: assess a bounded, reproducible experiment using existing methods. Novelty is not established; search recent work and inspect licenses before implementation. No verified dependencies claimed.

## Proposed contribution

Select one simple queue simulation; compare numerical results with the analytic M/M/1 baseline, then assess a separately sourced empirical workload if available.

## Evaluation

Test conservation and limiting cases, multiple seeds and confidence intervals; predeclare tolerance and separate calibration from validation. Without observed data, claim verification only.

Acceptance: publish executable configuration, raw results, failure cases and limitations; no improvement claimed without evidence.

## Experiment progress

Analytical verification pilot executed: all six tolerance checks passed across 30 runs. See [results and reproducibility instructions](../../experiments/SIM-14-results.md). Empirical validation remains open; registry status unchanged.

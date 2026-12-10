# SIM-14 analytical verification results

Code: experiments/sim14.py (94c9cdd). Python 3.13.5, local Linux execution of the same source. Run from repository root: python experiments/sim14.py. JSON stdout includes every seed's raw aggregate measurements, confidence intervals and acceptance decisions.

Design: service rate 1, arrival rates 0.2, 0.5, 0.8; seeds 0–9; horizon 100000, warmup 10000. Relative error tolerances fixed in code before execution: 10% mean population, 3% utilization. Approximate pointwise Student-t intervals across independent replications.

| Arrival rate | Mean population (95% CI) | Utilization (95% CI) | Population relative error | Utilization relative error |
|---|---|---|---|---|
| 0.2 | 0.250810 (0.247932–0.253688) | 0.200318 (0.198960–0.201676) | 0.3241% | 0.1589% |
| 0.5 | 0.998641 (0.983152–1.014130) | 0.499723 (0.496589–0.502857) | 0.1359% | 0.0555% |
| 0.8 | 4.024207 (3.918328–4.130086) | 0.801931 (0.799195–0.804666) | 0.6052% | 0.2414% |

All six tolerance checks passed; conservation assertions passed in all 30 runs. No empirical observations used. This is numerical verification of an idealized queue, not validation of real systems. No independent replication, heavy-traffic stress testing or warmup sensitivity study yet. Report is a summary; regenerate raw aggregates using the pinned code and Python version. No new scientific discovery claimed.

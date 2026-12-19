# Multi-seed measurement milestone — 30 November 2026

## Reproduction and architecture

Python 3.11+ is required; locally verified on Python 3.12.14. From the repository root, `python3 experiments/maintenance/batch.py` emits the committed `batch_results.json`. CI regenerates it and compares exact bytes. The optional chart uses Matplotlib 3.10.8; install `requirements-plot.txt` then run `plot_batch.py`. The chart is generated from measured JSON values, not drawn estimates. Use this repository commit with its scripts and JSON to reproduce the milestone.

```mermaid
flowchart TD
  A["30 workload seeds"] --> B["40 synthetic arrivals and durations per seed"]
  B --> C["Shared jobs for 1, 2 and 3 technicians"]
  C --> D["Per-seed mean waits and paired differences"]
  D --> E["Bootstrap whole seed observations"]
  E --> F["JSON: means, intervals and full run traces"]
  F --> G["Optional Matplotlib chart"]
```

The workload generator, FCFS queue and shift accounting are unchanged. Each seed has 40 arrival times uniformly drawn over 480 minutes and service times uniformly drawn over 10–40 minutes. Repairs can finish after shift end. The batch averages each seed's already rounded mean wait, preserving the existing 0.01-minute interface precision.

## Interval construction

For each scenario, sample 30 seed-level mean waits with replacement, compute their mean, and repeat 2,000 times with a local random generator seeded `20261130`. Sort the resampled means and linearly interpolate at positions `(n - 1) * 0.025` and `(n - 1) * 0.975`. Report this percentile bootstrap interval and the original mean. No global random state, API key or external data is used.

For capacity comparisons, first subtract each seed's comparison wait from its baseline wait. Bootstrap these paired differences as whole observations. Independently resampling two scenario distributions would discard their shared workload relationship. Positive differences mean less waiting with the comparison capacity; units are minutes, not percentages.

| Comparison | Mean wait reduction | Paired 95% bootstrap interval |
| --- | --- | --- |
| 1 → 2 technicians | 229.3420 min | 218.5456–240.3587 min |
| 1 → 3 technicians | 260.3647 min | 246.2690–275.5448 min |

`--seeds 10 11 12` and `--resamples 500` allow alternative experiments. At least two distinct integer workload seeds and 100 resamples are required. Seed/count order is normalized for reproducibility. The Python function also accepts distinct positive technician counts and a bootstrap seed. Defaults are recorded in the JSON configuration.

## Validation and interpretation

Ten tests passed locally: five existing queue tests and five batch tests. A hand-calculated interpolation fixture verifies percentile arithmetic; constant samples produce zero-width intervals. A paired fixture adds a large workload effect while preserving a constant two-minute capacity difference: the paired interval remains exactly `[2, 2]`. Additional tests check deterministic seed-order invariance, actual per-seed capacity behavior and invalid configurations. The seed-42 self-checking demo still passes.

The intervals describe finite-seed uncertainty for the mean of this synthetic model. They are not prediction intervals for the next shift, intervals for an individual job, or proof of real-world coverage. Thirty pseudorandom workloads are not factory observations. Increasing resamples refines the bootstrap calculation but does not add workload evidence. No factory calibration, model uncertainty, sensitivity to arrival/service distributions, preventive maintenance, spares or skill constraints is included. A high queue load can produce waits extending beyond a shift; mean wait and in-shift completion measure different outcomes.

Next compare reactive/preventive or priority policies with explicit assumptions and a fixed paired workload protocol. No release tag or complete application claim is attached to this development milestone.

The separate [2 December job-count evaluation](SENSITIVITY.md) now adds 20/40/60-job sensitivity and four sensitivity tests. The portable verification walkthrough adds four further checks (18 total). This original 40-job batch and its published snapshots remain unchanged; arrival/service-distribution and policy changes are still future work.

The separate [4 December repair-duration evaluation](SERVICE_VARIABILITY.md) now compares uniform, constant and two-point service while preserving this original experiment. The full maintenance suite has 26 tests; arrival-process and policy comparisons remain future work.

## Shared statistical helper repair — 19 December 2026

The [finite statistics boundary](STATISTICS_BOUNDARY.md) now extends validation to percentile/bootstrap observations and probabilities. Three regression methods reproduce prior acceptance of non-finite/boolean data and overflowing opposite-sign interpolation. Weighted interpolation is used only across zero; ordinary finite-input reports remain unchanged. This corrects the reusable helper, not the published synthetic workload generation or interval interpretation. Earlier test counts above are historical.

# Finite statistics boundary — 19 December 2026

The shared `batch.percentile` and `batch.bootstrap_mean` helpers now reject invalid observations before sorting or resampling. This extends the simulator's existing finite-minute boundary to the statistical calculations reused by the paired evaluations.

## Reproduce and verify

Python 3.11+, no packages. From the repository root:

```sh
python -m unittest discover -s experiments/maintenance -p test_batch.py -v
```

Eight methods check interpolation/endpoints, constant samples, paired workload inference, deterministic capacity/order behavior, invalid settings, rejected observation/probability types and finite extreme interpolation. The three added methods fail on the pre-fix source (15 failed subtests/eight errors); they pass on the corrected helper.

For the complete maintenance suite, including optional plotting controls when Matplotlib is installed:

```sh
python -m unittest discover -s experiments/maintenance -v
```

From `experiments/maintenance`, the numerical positive control is:

```python
import json
from batch import percentile, bootstrap_mean

assert percentile([-1e308, 1e308], 0.5) == 0
report = bootstrap_mean([-1e308, 1e308], resamples=100)
print(json.dumps(report, allow_nan=False))
# {"mean": 0.0, "bootstrap_percentile_95": [-1e+308, 1e+308]}
```

This deliberately extreme synthetic input tests arithmetic, not plausible repair durations or empirical interval coverage.

## Reproduced behavior and correction

| Input | Previous behavior | Corrected behavior |
| --- | --- | --- |
| Bootstrap observations `[NaN, 1]` | Non-finite mean and interval | `ValueError` before resampling |
| Bootstrap observations `[infinity, 1]` | Infinity/NaN report fields | `ValueError` before resampling |
| Bootstrap observations `[False, True]` | Treated as 0/1 measurements | `ValueError` before resampling |
| Percentile `[-1e308, 1e308]`, probability 0.5 | Infinity from overflowing endpoint difference | Finite median 0 |
| Percentile probability `True` or `False` | Accepted as 1 or 0 | `ValueError` |
| Nonnumeric/machine-range-exceeding observations | Inconsistent type/overflow exceptions | `ValueError` |

Both helpers reuse the original simulator's plain finite integer/float predicate; booleans, NaN, infinities, strings, None and integers beyond the float finiteness check are rejected. Percentile probability must be a finite plain number in [0, 1]. Negative observations remain valid for paired differences. Bootstrap retains its existing minimum two observations/100 resamples and deterministic local RNG.

The old interpolation formed `b - a`; opposite large signs can overflow despite finite endpoints. For an interval strictly spanning zero, weighted endpoint terms avoid that subtraction. The original expression remains for other intervals, preserving ordinary arithmetic and rounding. Tests cover the median, both interior quartiles, both endpoints, finite bootstrap bounds, strict JSON encoding and input preservation.

## Contribution, continuity and limits

Original Efanntyo correctness repair with synthetic controls; no upstream code/data is adapted and the existing MIT license applies. Scheduler, generator, policy assumptions, pairing protocol, resampling count and saved reports/charts are unchanged. Full behavioral/snapshot validation is recorded in the [run review](../../docs/reviews/2026-12-19-midday.md).

The defect is at the reusable helper boundary; current generated maintenance fixtures were already finite. No corrupted historical simulation result or changed staffing conclusion was demonstrated. These remain percentile intervals for the specified synthetic workload means, not individual prediction bounds, calibrated real-world coverage or arbitrary-precision statistics. More inner error draws and justified hierarchical uncertainty remain future work.

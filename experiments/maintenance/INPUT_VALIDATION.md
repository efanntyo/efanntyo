# Finite numeric workload contract

The `simulate(jobs, technicians, horizon=480)` Python API accepts an iterable of `(arrival, duration)` pairs. Time values must be plain finite Python `int` or `float` values, excluding booleans. Arrivals must be nonnegative; durations and horizon must be positive. Technicians must be a positive integer. Fractional minutes are supported.

All jobs are validated before sorting and horizon filtering: an invalid duration outside the shift is still an error, rather than silently skipped. Valid arrivals at or after the horizon remain excluded. A capacity product or scheduled completion outside finite numeric range raises `ValueError`. No truncated successful result is returned. Callers should catch that exception and correct their workload rather than replacing missing values with zero.

## Reproduced defect and correction

Before the 7 December 2026 correction, sign comparisons accepted `NaN` and infinity:

| Input | Previous behavior | Current behavior |
| --- | --- | --- |
| `simulate([(0, float('nan'))], 1)` | One unfinished job, zero utilization | `ValueError` |
| `simulate([(0, float('inf'))], 1)` | One unfinished job, full utilization | `ValueError` |
| `simulate([(0, 10)], 1, float('nan'))` | NaN utilization; strict JSON serialization fails | `ValueError` |
| `simulate([(1e308, 1e308)], 1, 1.5e308)` | Completion overflows to infinity but a plausible metric is returned | `ValueError` |

Rejecting invalid inputs prevents malformed workloads from masquerading as finite-horizon simulation evidence. This is not a change to the FCFS queue, arrival/service distributions or the interpretation of uncertainty intervals.

## Runnable controls

From the repository root, using Python 3.11+ and no external packages:

```sh
python3 - <<'PY'
import json
from experiments.maintenance.simulate import simulate

for jobs, horizon in [([(0, float('nan'))], 480),
                      ([(0, float('inf'))], 480),
                      ([(0, 10)], float('nan')),
                      ([(1e308, 1e308)], 1.5e308)]:
    try:
        simulate(jobs, 1, horizon)
    except ValueError:
        continue
    raise AssertionError('invalid workload accepted')

result = simulate(iter([(0.25, 0.5), (0.25, 0.5), (1.25, 100)]), 1, 1.25)
assert result['arrivals'] == result['completed_in_shift'] == 2
assert result['mean_wait_minutes_all_arrivals'] == 0.25
assert result['utilization_in_shift'] == 0.8
json.dumps(result, allow_nan=False)
print('PASS: four invalid workloads refused; fractional queue and strict JSON verified')
PY
```

The heredoc is for supporting shells. On Windows, save the Python block to a temporary `.py` file in the repository root and run it with `py`.

Run all maintenance regression tests and the existing demo:

```sh
python3 -m unittest discover -s experiments/maintenance -v
python3 experiments/maintenance/demo.py
```

30 tests passed on CPython 3.12.16/Linux, including four new methods covering non-finite values, invalid numeric types, overflow, generators, fractional times and strict JSON. The seed-42 walkthrough, full 30-seed batch, 270-scenario workload sensitivity and separate 270-scenario repair-duration evaluation retain their previous outputs byte for byte. No synthetic measurement has been rewritten to accommodate the fix.

This guard concerns the simulator API. The command-line generator still uses its fixed 40-job/480-minute workload and accepts only a seed argument; no arbitrary CSV importer, unit conversion, resource-limit guarantee or real factory validation is added. Very large valid workloads can still exhaust memory. Original implementation and correction by Efanntyo; no upstream engine or operational data is included.

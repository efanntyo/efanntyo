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


## 23 December — workload generator boundary

`events(seed=42, horizon=480, count=40)` now validates its own arguments before creating the local RNG or drawing workloads. Horizon must be a plain finite positive Python int/float; count must be a plain nonnegative integer. Booleans are excluded. Count 0 is supported but does not bypass horizon validation. Seed handling remains delegated to `random.Random` as before; this increment does not restrict or extend supported seed types.

Previously a NaN/infinite/zero/negative horizon could produce invalid or degenerate arrivals, negative counts silently produced empty workloads and Boolean counts behaved as zero/one. Some invalid numeric types raised incidental TypeError/OverflowError rather than controlled generator validation. The new guard raises ValueError at the generator rather than requiring a later scheduling call to notice malformed data. No partial workload is returned.

```sh
python3 -m unittest discover -s experiments/maintenance -p test_events.py -v
```

Three methods cover 20 invalid horizon/count-zero-or-two combinations, seven invalid count cases, valid empty generation, a fixed seed 7 sequence and fractional horizon. On unchanged baseline c1fd372 the two rejection methods produced 20 failed assertions/subtests and seven errors; the positive-input method passed. The fixed sequence was checked against actual baseline output before recording the final expected fixture. Valid generation still uses the same RNG, draw order, distributions, sorting and default 40-job/480-minute CLI workload.

This extends the generator API boundary; the earlier simulator guard above remains. The CLI still accepts only a seed argument. Large valid counts may exhaust resources; no arbitrary quota, new model, calibration, import format or factory-readiness guarantee is added. All data is original synthetic portfolio work under MIT, with no operational data or upstream generator imported.

After the generator repair, 110 maintenance methods passed including optional plotting controls; all 11 complete saved reports regenerated byte-for-byte. Historical JSON/SVG, default workload and existing uncertainty protocol remain unchanged.

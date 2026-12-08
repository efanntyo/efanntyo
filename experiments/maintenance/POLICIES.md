# Waiting-job policy comparison

## Run the complete experiment

From the repository root, using Python 3.11+ (no installation or API key):

```sh
python3 experiments/maintenance/demo_policies.py
python3 -m unittest discover -s experiments/maintenance -v
```

Windows: replace `python3` with `py`. The walkthrough can also run by absolute path from another directory. It regenerates all **180 scenarios** and raw schedule hashes, compares the full [saved report](policy_comparison_results.json), checks FCFS runs against the independent historical [batch](batch_results.json), and prints a compact [verified summary](policy_demo_results.json). A changed scenario, trace hash or baseline causes a nonzero exit before success output.

To emit the complete report independently:

```sh
python3 experiments/maintenance/policy_comparison.py
```

## Question and assumptions

Does selecting the shortest currently waiting repair improve average wait at the cost of long jobs? This original synthetic experiment holds every arrival/duration pair fixed within a seed and changes only waiting-job selection. It compares 30 seeds × 3 capacities × 2 policies over the original 480-minute, 40-job workload.

- **FCFS:** earliest arrival first, with duration then input index breaking exact arrival ties. This preserves the historical simulator's lexicographic tie convention, which is not strict caller-order FIFO at simultaneous arrivals.
- **Shortest available:** minimum exact duration among jobs that have already arrived; ties use arrival then input index. It never waits deliberately for a future shorter job and never preempts a running repair.
- Both policies use the earliest available technician; equal availability uses the lowest technician ID. An explicit clock prevents an idle technician from starting before a job arrives after an idle gap.
- The priority policy assumes exact repair duration is known at arrival. This is an oracle-information comparison; actual repairs usually need uncertain estimates. It is not an implementable staffing recommendation without estimating duration and validating prediction error.
- Only arrivals strictly before the horizon enter the queue. All admitted jobs eventually drain; wait statistics include jobs completed after the shift, while completion/utilization are clipped to the shift.

The existing `simulate.py`, `events()` generator and all historical reports are unchanged. A separate scheduler records job ID, arrival, duration, technician, start, end and wait in dispatch order. The report stores the SHA-256 of each raw trace and each workload using sorted-key compact strict JSON; per-seed raw metrics and FCFS baseline rows remain readable. Regeneration checks trace identity, not just aggregate counts. The hashes are reproducibility checks, not independent attestation or security signatures.

## Measured result: two technicians

| Metric (minutes) | FCFS, mean across seeds | Shortest available, mean across seeds | Paired change, shortest − FCFS (95% interval) |
| --- | ---: | ---: | --- |
| Mean wait, all admitted jobs | 36.7290 | 28.3857 | −8.3433 [−10.4106, −6.4103] |
| Mean wait, repairs longer than 25 minutes | 35.9294 | 46.5828 | +10.6534 [+8.3897, +13.0304] |
| Maximum wait within each seed | 88.1925 | 214.2753 | +126.0828 [+90.1375, +167.9397] |

The overall mean improves while long jobs wait longer and the mean of seed-level maxima increases. This result does not establish that the priority policy is better overall. The 25-minute cutoff is a fixed descriptive split, not a learned risk threshold. “Maximum” in the table is the **average of 30 per-seed maxima**, not the maximum over all pooled jobs; full runs also disclose p95 wait per scenario. Neither p95 nor maximum is an uncertainty interval.

Each interval uses 2,000 percentile bootstrap resamples of seed-level values (fixed bootstrap seed 20261130). Differences resample paired seed-level changes; repairs within a seed are not treated as independent observations. Mean waits are rounded to .01 minutes to preserve the historical baseline; max/long-job means use .0001 minutes before bootstrap. Intervals are pointwise model-based estimates, not simultaneous intervals, individual-job bounds or estimates for real factory operations. The same uniform workload is reused across capacities; arrival, repair distribution, deadline and skill variation are not explored here.

## Inspect a hand-calculated example

```python
import sys
sys.path.insert(0, 'experiments/maintenance')
from policy_comparison import schedule
jobs = [(0, 10), (1, 30), (2, 2)]
result = schedule(jobs, 1, 'shortest_available', horizon=50)
print([(r['job_id'], r['start'], r['wait']) for r in result['trace']])
# [(0, 0.0, 0.0), (2, 10.0, 8.0), (1, 12.0, 11.0)]
```

FCFS starts jobs 0/1/2 at 0/10/40. Shortest-available starts 0/2/1 at 0/10/12, reducing overall mean wait from 15.67 to 6.33 minutes but raising the 30-minute repair's wait from 9 to 11. This is a finite example of a trade-off; there is no proof of optimality or starvation freedom for an endless input stream.

## Tests and contribution boundary

Seven scheduler/experiment methods verify hand-calculated order/waits and long-job cost, no future lookahead/preemption, simultaneous-job ties, parallel idle-gap clock progression, exclusive technician timelines, exact FCFS equivalence, unchanged workload identities, horizon/empty/finite guards, paired arithmetic and invalid/order-independent configuration. Four walkthrough methods exercise another working directory, trace drift despite equal metrics, independent baseline drift and a corrupted real CLI with no false success output. The maintenance suite now contains **49 tests**.

The scheduler, evaluation, tests and documentation are new portfolio work by Efanntyo under this repository's MIT license. No external scheduler/source code, operational records or historical client implementation is included. The standard-library simulator remains independent of plotting packages. Next: estimated-duration policies, an explicit aging rule and criticality labels; model their trade-offs before describing them as improvements.

## Inspect individual jobs

Run `python3 experiments/maintenance/demo_policy_trace.py` for fixed-seed job-level evidence, or add `--full` to inspect all 40 paired jobs and both raw technician traces. It verifies saved schedule/workload hashes and physical job/technician constraints before printing. [Quickstart, actual delayed-job evidence, rounding and failing controls](VERIFYING_POLICY_TRACES.md). Six new walkthrough tests bring the maintenance suite to 55; the scheduler and all evaluation reports are unchanged.

# Inspect the jobs behind the policy trade-off

The [180-scenario report](POLICIES.md) records metrics and schedule hashes. This walkthrough exposes the actual paired jobs and raw technician timelines, so a reviewer can inspect who benefits and who waits longer.

From the repository root with Python 3.11+ (no dependencies):

```sh
python3 experiments/maintenance/demo_policy_trace.py
python3 experiments/maintenance/demo_policy_trace.py --full
```

Windows: use `py`. Both commands work by absolute path from another directory. Optional `--seed 0..29` and `--technicians 1`, `2` or `3` select an existing saved scenario; unsupported selections fail without success output. Default is **seed 0, two technicians**, fixed in advance for inspection rather than selected as the most dramatic of 30 seeds. This single-seed example is not a replacement for the multi-seed evaluation.

## What is checked

The command regenerates the same workload and both policies, checks its workload hash and exact saved metrics/raw-trace hashes, then separately verifies job identity, retained arrival/duration pairs, unique inclusion of all 40 jobs, start/end/wait arithmetic and non-overlapping service for each technician. It checks the selected scenario, not every bootstrap calculation; `demo_policies.py` remains the complete 180-scenario/baseline verifier.

Compact output includes both metric sets, fixed service total, the mean of raw paired job differences and the job with the largest positive wait change. `--full` additionally emits **all 40 paired job comparisons and both raw 40-row dispatch traces**, preserving exact trace values before rounding. The reported traces are the same objects whose hashes were checked. No files, database or network connection are created by either command; redirect stdout only to a new file if retaining output.

## Default observable evidence

| Same synthetic job 16 | FCFS | Shortest available |
| --- | ---: | ---: |
| Arrival, minutes | 243.811508 | 243.811508 |
| Repair duration, minutes | 37.985015 | 37.985015 |
| Wait, minutes | 31.658423 | 291.499570 |

The job's wait rises by **259.841146 minutes** although the seed-level overall mean falls from **37.88 to 31.88 minutes**. There are 40 jobs and **1,072.195757 minutes** of identical repair work in both schedules. The raw mean of paired job differences is **−6.005430 minutes**; it need not equal −6.00 because each displayed policy mean was already rounded to .01 minutes independently.

[Complete compact expected output](policy_trace_demo_results.json). These numbers concern seed 0 only. Job IDs are positions in the original generated workload, not dispatch order; the most-delayed job is selected from every job in that fixed workload. The output does not establish a fairness policy, a population effect, starvation freedom or a factory recommendation. Exact repair durations are still assumed known at arrival; future arrivals are not used and service is nonpreemptive.

## Negative controls and tests

Six new test methods check compact output/job selection; full traces from another working directory against saved hashes; changed workload/metric/hash rejection; duplicated/noninteger job IDs, wrong durations and overlapping technician intervals even when the saved hash is reanchored; unsupported selections; and an actual CLI failure on a corrupted temporary saved report with no success stdout. The complete maintenance suite now contains **55 tests**.

For a manual failing control, copy the lab into a temporary directory and replace the selected row's `trace_sha256` in `policy_comparison_results.json` with 64 zeros. Run the copied `demo_policy_trace.py`: it exits nonzero with `schedule or metrics differ`. Keep the original report unchanged. The automated subprocess test performs this control in an isolated temporary copy.

This is original reviewer tooling under the repository MIT license. Scheduler, generator, experiment protocol, bootstrap results and historical JSON reports are unchanged.

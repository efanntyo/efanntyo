# Verify and interpret the maintenance demo

This walkthrough helps a reviewer distinguish a reproducible synthetic result from evidence for a real maintenance decision. It uses the existing scripts and committed results; no package installation, factory data or plotting dependency is needed. Efanntyo wrote the queue experiments, bootstrap reporting, verification scripts and this guide. No upstream simulation engine is copied.

## Run from a fresh checkout

Python 3.11+ and Git are required. From a terminal:

```bash
git clone https://github.com/efanntyo/efanntyo.git efanntyo-portfolio
cd efanntyo-portfolio
python3 experiments/maintenance/demo.py
python3 experiments/maintenance/demo_sensitivity.py
python3 experiments/maintenance/demo_service_variability.py
```

On Windows, replace `python3` with `py`. Commands below assume this repository root. Each script prints JSON with `checks_passed: true` only after its comparisons pass and exits nonzero on a mismatch. Files are located relative to the script, so an absolute script path also works from another working directory.

| Walkthrough | What it verifies | Expected result |
| --- | --- | --- |
| `demo.py` | Seed-42 computation against its complete saved output | Mean waits 207.07 / 25.05 / 6.29 minutes for 1 / 2 / 3 technicians |
| `demo_sensitivity.py` | Full 20/40/60-job report plus independent 40-job batch baseline | 270 scenarios; `baseline_matches_batch: true` |
| `demo_service_variability.py` | Full uniform/constant/two-point report plus independent uniform batch baseline | 270 scenarios; `uniform_matches_batch: true` |

Exact compact outputs: [seed 42](sample_results.json), [job-count walkthrough](sensitivity_demo_results.json), [repair-duration walkthrough](service_variability_demo_results.json). The seed-42 script also includes verification metadata; sample_results.json is its scenario reference, not a byte-for-byte terminal transcript.

## What the repair-duration verifier connects

```mermaid
flowchart TD
    A[Seeded arrivals and duration draws] --> B[Three repair models]
    B --> C[Shared FCFS queue across capacities]
    C --> D[Traces and paired bootstrap report]
    D --> E{Walkthrough comparisons}
    F[Committed full report] --> E
    G[Original uniform batch] --> E
    E -->|Both match| H[Compact verified output]
    E -->|Mismatch| I[Nonzero exit without success output]
```

The full-report check covers every seed/model scenario and realized service total, not only aggregate means. The independent baseline check protects the original uniform experiment. These are consistency checks against committed references; a shared modeling error or inappropriate assumptions can still reproduce perfectly.

## Read one result without overstating it

For **two technicians**, the repair-duration walkthrough reports:

| Model | Mean wait | Paired change from uniform | Pointwise 95% interval for change |
| --- | --- | --- | --- |
| Uniform | 36.7290 min | Baseline | — |
| Constant | 33.3490 min | −3.3800 min | −8.1471 to 0.9707 |
| Two-point | 37.5593 min | +0.8303 min | −1.5609 to 3.3024 |

Both paired intervals contain zero. These runs do not establish a consistent direction for the mean change at this capacity; they also do not prove equivalence. Paired intervals resample the 30 seed-level differences, rather than subtracting two independent interval endpoints. They are not a range of individual repair waits or simultaneous coverage across all comparisons.

The models share a theoretical 25-minute duration mean, but realized total service work averages **1001.909085 / 1000 / 984 minutes** across the 30 seeds. Compare the `service_totals` rows before attributing a wait difference solely to duration variability. Actual sample work is not fixed between models. [Full protocol, chart and limitations](SERVICE_VARIABILITY.md).

## Exercise the failure checks safely

Run the existing focused regression suite:

```bash
python3 -m unittest discover -s experiments/maintenance -p test_demo_service_variability.py -v
```

Expect **4 tests, OK**. One test copies the required files to a temporary directory, changes a single completion count in that copy's full snapshot, and launches the real CLI. It verifies a nonzero exit, empty stdout and the `evaluation differs` diagnostic. Another mutates an in-memory independent batch reference and expects `baseline differs`. The repository's saved results remain intact. A changed trace with unchanged aggregates is rejected, and the success path is also run from another directory.

| Observed failure | Meaning and next check |
| --- | --- |
| `Repair-duration evaluation differs` | Computed full report differs from service_variability_results.json; inspect the code and per-run differences before intentionally regenerating a reference |
| `Uniform baseline differs` | Uniform rows no longer match batch_results.json; inspect baseline provenance and generator/queue changes |
| File-not-found or JSON parse error | Reference is missing or malformed; restore the matching checkout and verify the command path |
| Import failure before the walkthrough runs | Verify Python version and that the complete experiments/maintenance directory was checked out |

Do not overwrite a reference just to turn a failed check green. For an intentional model change, explain the change, inspect its outputs, preserve appropriate baseline comparisons and update the documentation with the same commit.

## Validation and scope

On 4 December 2026, all three CLI walkthroughs and the four focused tests above passed on Python 3.12.16/Linux from a fresh temporary archive of [9b0049e](https://github.com/efanntyo/efanntyo/commit/9b0049ee3e29600a5b41dd3de4968407c625a776). The complete 26-test suite and exact-byte report checks passed in [CI at that commit](https://github.com/efanntyo/efanntyo/actions/runs/47279619263). No code or numerical snapshot changes are introduced by this guide, so the unchanged full local suite was not repeated for the documentation edit.

These are development demonstrations. Uniform arrivals, independent synthetic workloads, an FCFS queue and identical technicians omit preventive policies, skills, travel, spares and calibration. Arrival-process and policy comparisons remain planned. No staffing recommendation, client deployment or complete planning-application release is implied.

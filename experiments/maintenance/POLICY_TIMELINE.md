# Verified policy timelines

![Same synthetic work under two policies](policy_trace_comparison.svg)

This figure makes the existing [policy trace walkthrough](VERIFYING_POLICY_TRACES.md) easier to inspect. It is a new visualization of the same synthetic data, not a new workload, scheduler, client project or measured production result.

## Read the figure

Both panels use **seed 0, two technicians and the identical 40 arrival/duration pairs**, with the same horizontal scale. Each bar starts at actual service start and has width equal to repair duration. Every job appears once per panel, including service after the dotted 480-minute shift boundary. Dark blue means duration over 25 minutes; light blue means at most 25. Orange highlights job 16's service. The dashed orange segment shows **only that job's** waiting interval, from arrival to service start; it is not technician service or an interval of uncertainty. Technician labels are one-based for display; raw traces retain zero-based IDs.

| Fixed-seed measure | FCFS | Shortest available repair |
| --- | ---: | ---: |
| Mean wait, all arrivals (minutes) | 37.88 | 31.88 |
| Job 16 wait (minutes, rounded for display) | 31.66 | 291.50 |
| Completed by shift end | 31/40 | 32/40 |

Job 16 is the largest wait increase among the 40 paired jobs **in the predetermined seed 0**, selected by the existing trace walkthrough. It is not selected from the most dramatic of the 30 seeds. Shortest-available repair assumes exact durations known at arrival and does not preempt running jobs or inspect future arrivals. This explanatory single-seed picture does not show sampling uncertainty, prove starvation or justify a staffing decision. For paired seed-mean changes and bootstrap intervals, use the separate [30-seed/180-scenario evaluation](POLICIES.md).

## Reproduce and verify

From the repository root, with Python 3.11+:

```sh
python -m pip install -r experiments/maintenance/requirements-plot.txt
python experiments/maintenance/plot_policy_trace.py --check
```

Matplotlib **3.10.8** is pinned in the existing optional plotting requirements. The simulation and non-rendering tests use the standard library. The generator recomputes schedules using `demo_policy_trace.inspect`, validating workload and raw trace hashes, saved metrics, job identities, timing and technician non-overlap before rendering. It then compares generated SVG bytes with the committed figure. `--check` writes no output artifact and exits nonzero without success stdout if validation or the comparison fails. Paths are relative to the script, so the command works from another working directory when invoked by absolute script path.

To regenerate the committed chart intentionally:

```sh
python experiments/maintenance/plot_policy_trace.py
# Optional local visual inspection:
python experiments/maintenance/plot_policy_trace.py --preview /tmp/policy-timeline.png
```

Regeneration replaces this script's designated SVG; `--preview` also writes the explicit PNG destination. Neither command changes simulation results. The SVG omits a date and fixes its hash salt, font settings and axes for reproducibility. Exact rendering bytes are checked on the pinned Linux/Python environment in CI; font/backend/transitive-dependency changes elsewhere can produce differences that need inspection rather than bypassing the check. SVG text remains searchable. This is not cryptographic attestation of the measurements.

## Checks and contribution boundary

CPython 3.12.16/Linux and Matplotlib 3.10.8: **59 maintenance tests passed**, including four new tests. Two dependency-free methods compare every bar against the verified raw traces, validate the highlighted waits, full extent/shift boundary and propagate saved-evidence failures. Two optional rendering methods check exact SVG/required labels and invoke the real CLI from another directory, including a corrupted-SVG control that must fail without false success stdout. The rendering class skips when Matplotlib is absent; the dedicated `maintenance-chart` CI job installs it, runs all four chart tests and checks the SVG. The ordinary maintenance and webhook jobs remain separate.

The PNG preview was visually inspected for readable labels, shared time scale, visible after-shift work and unclipped highlighted waits. The prior compact trace JSON still reproduces byte-for-byte. Scheduler/generator code, all previous JSON reports and their plots are unchanged. The figure/renderer/tests are original Efanntyo work under the repository MIT license, using synthetic records. No upstream implementation or confidential manufacturing data is bundled. No new feature or repository is counted as delivered by this visualization.

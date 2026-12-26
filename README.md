# Efanntyo

[![Tests](https://github.com/efanntyo/efanntyo/actions/workflows/tests.yml/badge.svg)](https://github.com/efanntyo/efanntyo/actions/workflows/tests.yml)

## Software development and applied AI

I build web applications, backend services and automation, and work on applied AI projects. My independent part-time software development experience dates to 2018. I have an electrical engineering background and experience collaborating remotely with international clients.

Based in Tangerang, Indonesia (UTC+7). Open to scoped remote freelance collaborations alongside my primary role; availability is agreed per engagement.

## Technical focus

- **Programming:** Python, JavaScript, TypeScript, PHP, C++, SQL and Java.
- **Backend and web:** Node.js, Express.js, React, Vue.js, Next.js, Laravel, MySQL and MongoDB.
- **Applied AI:** NLP, LangChain, RAG, PyTorch and computer vision.
- **Software quality:** debugging, black-box testing, regression testing, UI validation and technical handover.
- **Other development:** Unreal Engine C++, MetaTrader 5/MQL5, React Native and Flutter.

## Runnable portfolio labs

| Project | Demonstration | Run locally |
| --- | --- | --- |
| [Gymflex API Lab](https://github.com/efanntyo/gymflex-server-) | Strict TypeScript booking API, SQLite, member-token ownership/expiry, instance-local revocation/rotation and runnable demos | `npm run demo` |
| [LMS Retrieval Lab](https://github.com/efanntyo/LMS-laravel-) | BM25 evidence/citations with detached corpus snapshots, local HTTP adapter and labeled evaluation | `python demo.py` |
| [Python Data Quality Lab](https://github.com/efanntyo/python-data-quality-lab) | Schema-driven CSV checks, complete duplicate rejection, deterministic quality reports | `python3 demo.py` |
| [Webhook Failure Lab](https://github.com/efanntyo/webhook-failure-lab) | TypeScript partial-failure/replay lab, local SQLite receipts, bounded retries and read-only plans | `node demo-http.mjs` |
| [API Contract Change Lab](https://github.com/efanntyo/api-contract-change-lab) | Python directional field-presence checks, concrete witnesses and finite-domain evaluation | `python demo.py` |
| [Synthetic Dimensional Inspection](https://github.com/efanntyo/synthetic-dimensional-inspection) | C++17 raster/tolerance CLI, 459-case evaluation and 12-case pitch-sensitivity visuals | `python3 demo.py` |
| [Maintenance Queue Simulation](https://github.com/efanntyo/efanntyo/tree/main/experiments/maintenance) | 30-seed queue, workload/repair/arrival-pattern sensitivity and bootstrap intervals | `python3 experiments/maintenance/demo.py` |

![Synthetic multi-seed maintenance queue comparison](experiments/maintenance/batch_comparison.svg)

The [replicated estimate-error study](experiments/maintenance/ESTIMATE_REPLICATIONS.md) now runs 990 scenarios at two error severities, averaging five noise replicates per workload before workload-level bootstrap intervals. A separate [5/10/20-draw sensitivity study](experiments/maintenance/ESTIMATE_DRAW_SENSITIVITY.md) now checks exact noise prefixes and paired count contrasts across the same 30 workloads, without claiming convergence. Its [verified nine-panel figure](experiments/maintenance/ESTIMATE_DRAW_SENSITIVITY.md#verified-interval-figure--23-december) shows all capacities/metrics and pointwise intervals. Run `python3 experiments/maintenance/demo_estimate_replications.py` to verify the complete evidence and historical controls. The [direct ±50% minus ±25% comparison](experiments/maintenance/ESTIMATE_SEVERITY_CONTRAST.md) now adds paired workload-level intervals; run `python3 experiments/maintenance/demo_estimate_severity_contrast.py` to regenerate and verify it. A [verified interval figure](experiments/maintenance/ESTIMATE_SEVERITY_CONTRAST.md#verified-visualization) now shows all three capacities and the maximum-wait uncertainty.

Gymflex's [two-process revocation boundary walkthrough](https://github.com/efanntyo/gymflex-server-/blob/main/docs/REVOCATION_RESTART.md) now demonstrates that SQLite bookings persist while instance-local revocation resets on restart. This makes the current limitation directly testable. The [database setup guard](https://github.com/efanntyo/gymflex-server-/blob/main/docs/DATABASE_SETUP.md#negative-version-marker--18-december-2026) also rejects negative version markers without changing database bytes. Run `npm run demo:database-guard` in Gymflex for actual CLI rejection/preservation cases and an empty-database HTTP positive control. Gymflex also returns generic 400 JSON for URL-parser failures; [literal-target regressions](https://github.com/efanntyo/gymflex-server-/blob/main/docs/REQUEST_TARGETS.md) cover memory and SQLite while retaining valid routing and continued health/capacity. The [LMS HTTP adapter](https://github.com/efanntyo/LMS-laravel-/blob/main/docs/HTTP_SERVICE.md#19-december--malformed-request-target-regression) now returns generic 400 JSON for URL-parser failures while preserving valid retrieval outputs.

Gymflex's [UTF-8 body controls](https://github.com/efanntyo/gymflex-server-/blob/main/docs/UTF8_BODY.md) now reject malformed encoding before booking mutation and preserve valid multibyte class IDs across HTTP chunks, with exact 16 KiB byte-boundary tests in memory/SQLite. Try `npm run demo:utf8` in Gymflex for the [isolated, self-checking HTTP walkthrough](https://github.com/efanntyo/gymflex-server-/blob/main/docs/UTF8_BODY.md#one-command-walkthrough), including complete expected output and caller-file preservation controls.

Open each project for its clone/setup instructions, a self-checking walkthrough and an engineering contribution map.

Maintenance's [finite-statistics walkthrough](experiments/maintenance/STATISTICS_BOUNDARY.md) now checks 18 rejected cases, finite arithmetic controls and the full historical 90-scenario report. Run `python3 experiments/maintenance/demo_statistics.py`; corrupted evidence or regressed helper behavior fails without success output. The [generator input boundary](experiments/maintenance/INPUT_VALIDATION.md#23-december--workload-generator-boundary) also rejects invalid horizons/counts before generating workloads, while preserving historical results.

The maintenance lab also includes a [270-scenario workload evaluation](experiments/maintenance/SENSITIVITY.md) with a chart and a one-command verification walkthrough: `python3 experiments/maintenance/demo_sensitivity.py`.

A separate [repair-duration evaluation](experiments/maintenance/SERVICE_VARIABILITY.md) compares three equal-mean service models using paired workloads, realized repair totals and uncertainty intervals. Verify it with `python3 experiments/maintenance/demo_service_variability.py`.

The [arrival-pattern evaluation](experiments/maintenance/ARRIVAL_PATTERNS.md) holds repair work fixed while comparing uniform, regular and two-burst timing. Run `python3 experiments/maintenance/demo_arrivals.py` to verify all 270 scenarios and the original uniform baseline.

The [waiting-job policy comparison](experiments/maintenance/POLICIES.md) demonstrates why lower average wait can coexist with longer waits for long repairs. Verify all 180 paired scenarios with `python3 experiments/maintenance/demo_policies.py`.

The [verified maintenance timeline](experiments/maintenance/POLICY_TIMELINE.md) shows the same 40 jobs under both scheduling policies, including job 16's longer wait despite a lower average. All service intervals, work after shift end and the shared time scale are visible.

![Verified synthetic maintenance timelines](experiments/maintenance/policy_trace_comparison.svg)

A separate [aging-policy evaluation](experiments/maintenance/AGING.md) tests a 60-minute waiting-age override on the same 30 paired synthetic workloads. It reports the average/maximum-wait trade-off against both FCFS and shortest-available repair; the threshold is a dispatch priority, not a deadline guarantee.

The [aging-threshold sensitivity](experiments/maintenance/THRESHOLDS.md) compares 30/60/120-minute overrides on 270 paired synthetic scenarios, exposing the mean-wait versus maximum/long-job-delay trade-off. Verify it with `python3 experiments/maintenance/demo_thresholds.py`.

![Verified two-technician aging-threshold trade-offs with pointwise bootstrap intervals](experiments/maintenance/threshold_comparison.svg)

The [threshold chart verification](experiments/maintenance/THRESHOLDS.md#verified-visualization) regenerates the full evidence before checking SVG bytes.

The [supplied-duration-estimate walkthrough](experiments/maintenance/ESTIMATES.md) now separates estimated dispatch priorities from actual repair times. Run `python3 experiments/maintenance/demo_estimates.py` for the three-job control; a [270-scenario paired estimate-error study](experiments/maintenance/ESTIMATE_ERRORS.md) now tests perfect/common-scale/binary-noise inputs. Verify it with `python3 experiments/maintenance/demo_estimate_errors.py`.

The [verified estimate-error chart](experiments/maintenance/ESTIMATE_ERRORS.md#verified-visualization) makes the paired mean/maximum/long-job trade-off visible. Its check regenerates the full 270-scenario evidence before comparing the SVG.

![Synthetic maintenance estimate-error trade-offs with pointwise intervals](experiments/maintenance/estimate_error_comparison.svg)

[Webhook Failure Lab](https://github.com/efanntyo/webhook-failure-lab) was delivered as a standalone synthetic lab on **12 December 2026**: 85 runtime tests and nine self-checking walkthroughs, with successful default-branch CI. Interrupted active events remain blocked; reconciliation plans/exports are read-only and transactional recovery remains unfinished. [Delivery evidence](docs/reviews/2026-12-12-webhook-delivery.md).

The earlier [profile incubator](experiments/webhook-failure/README.md) is retained as a historical source snapshot. Future webhook implementation work belongs in the standalone repository. The [export verifier](docs/delivery/WEBHOOK_EXPORT.md) preserves reproducibility; it does not replace remote delivery checks.

[API Contract Change Lab](https://github.com/efanntyo/api-contract-change-lab) was delivered on **19 December 2026** with 23 tests, four self-checking commands and successful Python 3.11–3.13 CI. The [delivery review](docs/reviews/2026-12-19-contract-delivery.md) records source provenance, all 29 verified files and limits. Its normalized field-presence format is not full OpenAPI compatibility checking. The profile incubator remains a historical source snapshot; further implementation belongs in the standalone repo.

These are new portfolio demonstrations using synthetic data. [Full repository index](docs/PROJECTS.md) · [Development roadmap](docs/ROADMAP.md) · [Source and contribution policy](CONTRIBUTING.md) · [Community contributions](docs/COMMUNITY.md)

## Selected client engagements

| Engagement | My work | Reference |
| --- | --- | --- |
| Unreal Engine C++ Feature Implementations | Scoped additions to an existing Unreal Engine codebase | [Case study](docs/case-studies/unreal-engine-cpp.md) |
| Advanced MT5 Trading EA | Trading automation engagement using MetaTrader 5 | [Case study](docs/case-studies/mt5-trading-automation.md) |
| AI Strategy for LMS | Generative AI roadmap and architecture consulting | [Case study](docs/case-studies/lms-ai-strategy.md) |

These case studies document client engagements. They are separate from runnable software repositories; client source code is not included here.

## Client feedback

My [Freelancer profile](https://www.freelancer.com/u/efanntyo) shows a 4.9/5 rating across 28 reviews and 8 recommendations, with Preferred Freelancer and Verified by Freelancer badges. Figures checked on 29 November 2026.

## Education and research

- Bachelor of Electrical Engineering, Universitas Pelita Harapan, 2019-2022.
- Diploma III in Electrical Engineering, Politeknik Gajah Tunggal, 2014-2017.
- Research experience includes masked-face recognition using SSD/ResNet, CNN-based attendance and neural networks for industrial training software.

## Contact

- [LinkedIn](https://www.linkedin.com/in/efanntyo)
- [Freelancer](https://www.freelancer.com/u/efanntyo)
- Email: efantyo@gmail.com

The [pinned contract-lab exporter](docs/delivery/CONTRACT_EXPORT.md) preserves reproducible historical source extraction. Standalone publication and its own matrix are now verified in the delivery review.

LMS now [rejects invalid UTF-8 query bytes before retrieval](https://github.com/efanntyo/LMS-laravel-/blob/main/docs/HTTP_SERVICE.md#22-december--strict-query-utf-8-decoding), while preserving valid encoded Unicode and prior evaluation outputs. Run `python demo_query_encoding.py` in LMS for the [portable real-service walkthrough](https://github.com/efanntyo/LMS-laravel-/blob/main/docs/QUERY_ENCODING_DEMO.md), including complete output and verified child cleanup.

[Synthetic Dimensional Inspection](https://github.com/efanntyo/synthetic-dimensional-inspection) was delivered on 26 December with verified standalone CI and a fresh remote clone. Its 459-case finite evaluation and 12-case pitch chart demonstrate synthetic acceptance boundaries, not factory accuracy. The profile incubator is historical; future inspection work belongs in the standalone repository. [Delivery evidence](docs/reviews/2026-12-26-inspection-delivery.md).

Gymflex now [checks its managed schema-1 layout before reopening](https://github.com/efanntyo/gymflex-server-/blob/main/docs/DATABASE_SETUP.md#24-december--managed-schema-1-compatibility). Compatible files reopen without DDL, reseeding or a version write; incompatible layouts are rejected with byte/lock-preservation controls. This is a conservative setup boundary, not an upgrade migration or row-integrity guarantee.

Maintenance now supports [explicitly named error streams](experiments/maintenance/ESTIMATE_REPLICATIONS.md#explicit-error-stream-selection--24-december-2026) for later fresh-draw checks. `--noise-stream 0` selects a new recorded namespace; omission preserves the historical report. Stream names do not establish independence or adequate draw counts.

Try `python3 experiments/maintenance/demo_noise_stream.py` for the [self-checking legacy/0/1 stream walkthrough](experiments/maintenance/ESTIMATE_REPLICATIONS.md#one-command-real-cli-walkthrough): actual CLI children, complete report hashes and retained historical controls, with 30 workload inference units per report.

LMS now [validates corpus records before indexing](https://github.com/efanntyo/LMS-laravel-/blob/main/docs/CORPUS_VALIDATION.md), rejecting blank/non-string IDs and malformed required fields before citation failures. Valid rankings, detached evidence and development evaluation results remain unchanged.

The maintenance lab now includes a [finite stream/count study](experiments/maintenance/STREAM_COUNT_STUDY.md): 5 versus 20 draws on four named streams, with paired workload-level summaries and descriptive stream ranges. Run `python3 experiments/maintenance/stream_count_study.py --check`. The 3,240 scheduled cases reuse 30 workloads and do not establish adequate draw counts.

The [verified stream/count figure](experiments/maintenance/STREAM_COUNT_STUDY.md#verified-interval-figure--25-december-evening) now shows each stream and the within-workload selected-stream average separately, with pointwise intervals and explicit scale/inference limits.


Gymflex now supports [trusted instance-local token replacement](https://github.com/efanntyo/gymflex-server-/blob/main/docs/ROTATION.md), preserving member ownership/expiry and denying historical token reuse within the instance. The runnable embedding example and both-store tests include an admitted partial POST. Restart/shared-instance durability remains outside this increment.


Maintenance now includes a [leave-one-workload influence diagnostic](experiments/maintenance/WORKLOAD_INFLUENCE.md): all 30 omissions per metric expose the finite-cohort sensitivity of the existing stream/count means. Run `python3 experiments/maintenance/workload_influence.py --check`. These descriptive ranges are separate from bootstrap uncertainty and do not establish draw adequacy.

# Repository index

Inventory updated: 26 December 2026; see the dated review for commit-specific checks. Status describes published contents, not historical client delivery.

| Repository | Current status |
| --- | --- |
| [LMS-laravel-](https://github.com/efanntyo/LMS-laravel-) | Offline retrieval + local HTTP success/error walkthrough, 41 tests/five walkthroughs including early corpus object/ID/text validation, portable real-service encoding checks, strict UTF-8 query rejection and malformed-target JSON rejection, detached corpus/view/result snapshots, early malformed-dataset rejection and 16-case synthetic recall/precision/MRR/abstention evaluation, plus a real-CLI full-snapshot walkthrough and explicit cutoff denominators |
| [gymflex-server-](https://github.com/efanntyo/gymflex-server-) | Strict TypeScript + SQLite + optional member-token auth/expiry; post-body expiry recheck, database setup guard including negative-marker rejection, 66 tests including trusted instance-local rotation, historical-token reuse denial, post-body replacement checks and managed schema-1 compatibility/preservation, malformed-target 400 JSON controls and strict UTF-8 body/chunk/16 KiB byte-boundary controls and nine walkthroughs, including portable isolated UTF-8 HTTP/byte-limit checks, including isolated database acceptance/preservation, trusted in-process revocation, a two-process reset/retained-booking check and three-process manual provisioning |
| [python-data-quality-lab](https://github.com/efanntyo/python-data-quality-lab) | Runnable Python CSV validation CLI; inventory/maintenance schemas, clean/reject reports, 52 tests, explicit numeric/date cross-field rules, nine isolated scaling measurements with a saved-evidence verifier, three reproducible demos and passing Python 3.11–3.13 CI |
| [webhook-failure-lab](https://github.com/efanntyo/webhook-failure-lab) | Delivered 12 December: strict TypeScript, memory/SQLite replay receipts, loopback HTTP, bounded opt-in retries, read-only planning/export, 85 runtime tests and nine walkthroughs; interrupted recovery remains pending |
| [api-contract-change-lab](https://github.com/efanntyo/api-contract-change-lab) | Delivered 19 December: Python normalized required-field comparison, presence witnesses, 23 tests/four commands, 4,225-pair finite-domain evaluation and passing Python 3.11–3.13 CI; no full OpenAPI/runtime compatibility guarantee |
| [synthetic-dimensional-inspection](https://github.com/efanntyo/synthetic-dimensional-inspection) | Delivered 26 December: C++17 rectangle/tolerance CLI; 28 tests, 459-case evaluation, 12-case ideal pitch study, two verified visuals and passing Python 3.11–3.13 CI; synthetic rasters only |
| [gymfelx-Mobile-](https://github.com/efanntyo/gymfelx-Mobile-) | Planning; no application source |
| [gymflex-admin-panel-](https://github.com/efanntyo/gymflex-admin-panel-) | Planning; no application source |
| [gymflex-localadminpanel-](https://github.com/efanntyo/gymflex-localadminpanel-) | Planning; no application source |
| [Videbuck-mobile-](https://github.com/efanntyo/Videbuck-mobile-) | Planning; no application source |
| [videbucks-admin-](https://github.com/efanntyo/videbucks-admin-) | Planning; no application source |
| [videbucks-server-](https://github.com/efanntyo/videbucks-server-) | Planning; no application source |
| [videbuck-web-](https://github.com/efanntyo/videbuck-web-) | Planning; no application source |
| [Laundry-flutter-](https://github.com/efanntyo/Laundry-flutter-) | Planning; no application source |
| [PHP-PDF-processing-](https://github.com/efanntyo/PHP-PDF-processing-) | Planning; no application source |
| [efanntyo](https://github.com/efanntyo/efanntyo) | Profile, case studies + 30-seed simulation, job-count/repair-duration/arrival-pattern sensitivity, bootstrap intervals, finite-input/overflow guards, paired FCFS/shortest-available policy evaluation, inspectable paired job/technician traces, a verified policy timeline, a 270-scenario aging-policy evaluation plus paired 30/60/120-minute threshold sensitivity with a verified interval chart plus optional supplied-duration estimates plus a 270-scenario paired error study with a verified interval chart and a separate 990-scenario replicated error-severity study with direct paired severity intervals, a verified three-capacity interval chart and 134 tests with optional plotting dependencies and descriptive leave-one-workload influence and generator horizon/count guards, finite-statistics/overflow controls, a portable 18-rejection/90-scenario statistics walkthrough and nested 5/10/20-draw sensitivity using 30 workload inference units with a verified nine-panel interval figure |

The 16 portfolio repositories above are indexed by their published contents; shared documentation conventions do not establish application readiness. Keep the working labs as the primary entry points. Planning repositories should be promoted only when a runnable implementation and evidence have been published.

## Open-source contribution forks

| Repository | Purpose and origin |
| --- | --- |
| [rank_bm25](https://github.com/efanntyo/rank_bm25) | Fork of dorianbrown/rank_bm25 for [documentation PR #67](https://github.com/dorianbrown/rank_bm25/pull/67); open, not yet merged |

This contribution fork was added on 30 November 2026. Its upstream layout, copyright and license are retained; it is separate from the original portfolio labs and planning repositories.

## Weekly delivery — 12 December 2026

[Webhook Failure Lab](https://github.com/efanntyo/webhook-failure-lab) is now the **fifth runnable showcase**, after a fresh remote clone matched all 55 published files and [standalone CI 48911026996](https://github.com/efanntyo/webhook-failure-lab/actions/runs/48911026996) passed at `baa920eeaf8a6a4dc2db5305c7e21aa6fbfc57ed`. Its HTTP walkthrough also passed from that clone. This is a bounded synthetic lab, not a complete authenticated service or transactional recovery implementation.

The portfolio now contains 14 repositories (five runnable, nine planning), plus the separate contribution fork. [Delivery/provenance review](reviews/2026-12-12-webhook-delivery.md). The [old incubator](../experiments/webhook-failure/README.md) is preserved as a historical snapshot; future webhook code changes belong in the standalone repo. Do not recreate it in another daily/weekly task.

## Weekly delivery — 19 December 2026

[API Contract Change Lab](https://github.com/efanntyo/api-contract-change-lab) is the **sixth runnable showcase**, published at `3c1c31bdc6c67b71aae8de1380807200dbc7c6d4` with [successful own matrix](https://github.com/efanntyo/api-contract-change-lab/actions/runs/50436287672). Fresh clone: all 29 files match; 23 tests and four complete output checks passed. [Delivery/provenance/limits](reviews/2026-12-19-contract-delivery.md).

Current inventory: 15 public portfolio repositories (six runnable, nine planning), plus the separate contribution fork. The 12 December counts above are historical. The profile incubator/exporter is retained as source history; new contract implementation belongs only in the standalone repo.

Next target: 26 December. The [20 December review](reviews/2026-12-20-portfolio-review.md) selected [Synthetic Dimensional Inspection](../experiments/dimensional-inspection/README.md): an implemented C++17 CPU-only rectangle/tolerance CLI with a portable demo and 28 methods, including a [verified six-panel raster walkthrough](../experiments/dimensional-inspection/EVALUATION.md#verified-visual-walkthrough). Its [459-case finite evaluation](../experiments/dimensional-inspection/EVALUATION.md) now checks 108 geometry/calibration combinations with a full trace; [pinned standalone export rehearsal](delivery/INSPECTION_EXPORT.md) is implemented and tested; standalone publication/own CI remain pending. It remains profile incubation. Six delivered showcases remain; no seventh delivery or duplicate repo is claimed.

The inspection candidate also includes a [separate synthetic pitch-sensitivity study](../experiments/dimensional-inspection/CALIBRATION.md): 12 actual CLI cases with exact ideal-model interval labels, not measured physical calibration uncertainty.

[23 December consolidated review](reviews/2026-12-23-portfolio-review.md) retains six delivered showcases and the existing 26 December target. The candidate now includes a [verified interval visualization](../experiments/dimensional-inspection/CALIBRATION.md#verified-interval-visualization--23-december) of its 12 sampled pitch outcomes and ideal-model bounds; it remains incubation.


## Weekly delivery — 26 December 2026

[Synthetic Dimensional Inspection](https://github.com/efanntyo/synthetic-dimensional-inspection) is the **seventh runnable showcase**, published at `34f07b1ae2fda74bde0377aa762ca18f5c967363` with [successful own matrix](https://github.com/efanntyo/synthetic-dimensional-inspection/actions/runs/51893457307). All 26 published files match the tested package; final manifest hashes match. Fresh-clone demo and both visual regeneration checks passed. [Delivery/provenance/limits](reviews/2026-12-26-inspection-delivery.md). Earlier six-showcase/incubation counts are dated history. Current inventory:16 public portfolio repos (seven runnable/nine planning) plus a separate contribution fork; private contents excluded.

Next target:2 January 2027. [Machine Event Timeline candidate brief](delivery/MACHINE_EVENT_TIMELINE.md) prepares a distinct event-to-interval Python workflow; specification only, no eighth delivery or second repo this period. Reassess at the existing29 December review. Preserve existing showcase maintenance.

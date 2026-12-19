# Repository index

Inventory updated: 19 December 2026; see the dated review for commit-specific checks. Status describes published contents, not historical client delivery.

| Repository | Current status |
| --- | --- |
| [LMS-laravel-](https://github.com/efanntyo/LMS-laravel-) | Offline retrieval + local HTTP success/error walkthrough, 31 tests including malformed-target JSON rejection, detached corpus/view/result snapshots, early malformed-dataset rejection and 16-case synthetic recall/precision/MRR/abstention evaluation, plus a real-CLI full-snapshot walkthrough and explicit cutoff denominators |
| [gymflex-server-](https://github.com/efanntyo/gymflex-server-) | Strict TypeScript + SQLite + optional member-token auth/expiry; post-body expiry recheck, database setup guard including negative-marker rejection, 42 runtime tests and eight walkthroughs, including isolated database acceptance/preservation, trusted in-process revocation, a two-process reset/retained-booking check and three-process manual provisioning |
| [python-data-quality-lab](https://github.com/efanntyo/python-data-quality-lab) | Runnable Python CSV validation CLI; inventory/maintenance schemas, clean/reject reports, 52 tests, explicit numeric/date cross-field rules, nine isolated scaling measurements with a saved-evidence verifier, three reproducible demos and passing Python 3.11–3.13 CI |
| [webhook-failure-lab](https://github.com/efanntyo/webhook-failure-lab) | Delivered 12 December: strict TypeScript, memory/SQLite replay receipts, loopback HTTP, bounded opt-in retries, read-only planning/export, 85 runtime tests and nine walkthroughs; interrupted recovery remains pending |
| [gymfelx-Mobile-](https://github.com/efanntyo/gymfelx-Mobile-) | Planning; no application source |
| [gymflex-admin-panel-](https://github.com/efanntyo/gymflex-admin-panel-) | Planning; no application source |
| [gymflex-localadminpanel-](https://github.com/efanntyo/gymflex-localadminpanel-) | Planning; no application source |
| [Videbuck-mobile-](https://github.com/efanntyo/Videbuck-mobile-) | Planning; no application source |
| [videbucks-admin-](https://github.com/efanntyo/videbucks-admin-) | Planning; no application source |
| [videbucks-server-](https://github.com/efanntyo/videbucks-server-) | Planning; no application source |
| [videbuck-web-](https://github.com/efanntyo/videbuck-web-) | Planning; no application source |
| [Laundry-flutter-](https://github.com/efanntyo/Laundry-flutter-) | Planning; no application source |
| [PHP-PDF-processing-](https://github.com/efanntyo/PHP-PDF-processing-) | Planning; no application source |
| [efanntyo](https://github.com/efanntyo/efanntyo) | Profile, case studies + 30-seed simulation, job-count/repair-duration/arrival-pattern sensitivity, bootstrap intervals, finite-input/overflow guards, paired FCFS/shortest-available policy evaluation, inspectable paired job/technician traces, a verified policy timeline, a 270-scenario aging-policy evaluation plus paired 30/60/120-minute threshold sensitivity with a verified interval chart plus optional supplied-duration estimates plus a 270-scenario paired error study with a verified interval chart and a separate 990-scenario replicated error-severity study with direct paired severity intervals, a verified three-capacity interval chart and 101 tests with optional plotting dependencies |

The 14 portfolio repositories above are indexed by their published contents; shared documentation conventions do not establish application readiness. Keep the working labs as the primary entry points. Planning repositories should be promoted only when a runnable implementation and evidence have been published.

## Open-source contribution forks

| Repository | Purpose and origin |
| --- | --- |
| [rank_bm25](https://github.com/efanntyo/rank_bm25) | Fork of dorianbrown/rank_bm25 for [documentation PR #67](https://github.com/dorianbrown/rank_bm25/pull/67); open, not yet merged |

This contribution fork was added on 30 November 2026. Its upstream layout, copyright and license are retained; it is separate from the original portfolio labs and planning repositories.

## Weekly delivery — 12 December 2026

[Webhook Failure Lab](https://github.com/efanntyo/webhook-failure-lab) is now the **fifth runnable showcase**, after a fresh remote clone matched all 55 published files and [standalone CI 48911026996](https://github.com/efanntyo/webhook-failure-lab/actions/runs/48911026996) passed at `baa920eeaf8a6a4dc2db5305c7e21aa6fbfc57ed`. Its HTTP walkthrough also passed from that clone. This is a bounded synthetic lab, not a complete authenticated service or transactional recovery implementation.

The portfolio now contains 14 repositories (five runnable, nine planning), plus the separate contribution fork. [Delivery/provenance review](reviews/2026-12-12-webhook-delivery.md). The [old incubator](../experiments/webhook-failure/README.md) is preserved as a historical snapshot; future webhook code changes belong in the standalone repo. Do not recreate it in another daily/weekly task.

## Next weekly candidate — 19 December 2026

[API Contract Change Lab](../experiments/api-contract-change/README.md) is now runnable incubation inside the profile: original Python normalized flat required-field comparison, deterministic findings, fail-closed validation, input hashes, CLI exit gates, field-presence counterexamples, 23 tests with strict report-type verification and a finite-domain semantic evaluation, executable scope/lossy-projection controls and actual subprocess demos. Selected in the [14 December review](reviews/2026-12-14-portfolio-review.md) from current primary release activity/CV fit and portfolio differentiation. It is not full OpenAPI support, a new standalone repository or a sixth delivered showcase. Keep count at 14 portfolio/five delivered runnable/nine planning plus separate fork until standalone delivery and own CI are verified.

A [pinned export rehearsal](delivery/CONTRACT_EXPORT.md) now validates the contract candidate in isolation: seven exporter methods plus all 23 candidate methods/four self-checking commands, source/license hashes and standalone quickstart/CI configuration. This does not change repository or delivered-showcase counts.

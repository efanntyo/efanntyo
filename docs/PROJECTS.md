# Repository index

Inventory updated: 11 December 2026; see the dated review for commit-specific checks. Status describes published contents, not historical client delivery.

| Repository | Current status |
| --- | --- |
| [LMS-laravel-](https://github.com/efanntyo/LMS-laravel-) | Offline retrieval + local HTTP success/error walkthrough, 16 tests and 16-case synthetic recall/abstention evaluation |
| [gymflex-server-](https://github.com/efanntyo/gymflex-server-) | Strict TypeScript + SQLite + optional member-token auth/expiry; post-body expiry recheck, database setup guard, 27 runtime tests and five walkthroughs (including a three-process manual-provisioning check) |
| [python-data-quality-lab](https://github.com/efanntyo/python-data-quality-lab) | Runnable Python CSV validation CLI; inventory/maintenance schemas, clean/reject reports, 52 tests, explicit numeric/date cross-field rules, nine isolated scaling measurements with a saved-evidence verifier, three reproducible demos and passing Python 3.11–3.13 CI |
| [gymfelx-Mobile-](https://github.com/efanntyo/gymfelx-Mobile-) | Planning; no application source |
| [gymflex-admin-panel-](https://github.com/efanntyo/gymflex-admin-panel-) | Planning; no application source |
| [gymflex-localadminpanel-](https://github.com/efanntyo/gymflex-localadminpanel-) | Planning; no application source |
| [Videbuck-mobile-](https://github.com/efanntyo/Videbuck-mobile-) | Planning; no application source |
| [videbucks-admin-](https://github.com/efanntyo/videbucks-admin-) | Planning; no application source |
| [videbucks-server-](https://github.com/efanntyo/videbucks-server-) | Planning; no application source |
| [videbuck-web-](https://github.com/efanntyo/videbuck-web-) | Planning; no application source |
| [Laundry-flutter-](https://github.com/efanntyo/Laundry-flutter-) | Planning; no application source |
| [PHP-PDF-processing-](https://github.com/efanntyo/PHP-PDF-processing-) | Planning; no application source |
| [efanntyo](https://github.com/efanntyo/efanntyo) | Profile, case studies + 30-seed simulation, job-count/repair-duration/arrival-pattern sensitivity, bootstrap intervals, finite-input/overflow guards, paired FCFS/shortest-available policy evaluation, inspectable paired job/technician traces, a verified policy timeline, a 270-scenario aging-policy evaluation and 67 tests with optional plotting dependencies |

The 13 portfolio repositories above are indexed by their published contents; shared documentation conventions do not establish application readiness. Keep the working labs as the primary entry points. Planning repositories should be promoted only when a runnable implementation and evidence have been published.

## Open-source contribution forks

| Repository | Purpose and origin |
| --- | --- |
| [rank_bm25](https://github.com/efanntyo/rank_bm25) | Fork of dorianbrown/rank_bm25 for [documentation PR #67](https://github.com/dorianbrown/rank_bm25/pull/67); open, not yet merged |

This contribution fork was added on 30 November 2026. Its upstream layout, copyright and license are retained; it is separate from the original portfolio labs and planning repositories.

## Weekly candidate incubation

[Webhook Failure Lab dispatcher](../experiments/webhook-failure/README.md) is an implemented first increment inside the profile repository: strict TypeScript, process-local and local SQLite completion ledgers, 85 tests/nine walkthroughs, evidence-bound read-only reconciliation plans with a no-overwrite JSON export CLI, bounded explicitly retryable handler recovery, a real loopback HTTP partial-replay walkthrough, three original demos, a three-process SQLite restart walkthrough and read-only interrupted-delivery evidence. It is not yet a separate delivered repository and does not change the four-showcase count. SQLite receipts now survive restart between settled attempts; bounded retry is now implemented at the ledger API; read-only reconciliation planning is implemented; transactional application/quiescence enforcement and durable scheduling remain pending for the 12 December candidate.

The [standalone export rehearsal](delivery/WEBHOOK_EXPORT.md) now copies a pinned committed snapshot with MIT license, generated standalone README/CI and a file-hash manifest, then runs full verification in isolation. It passed 85 tests/nine walkthroughs on the checked source. This preparation does not itself create/deliver the fifth repository; transactional recovery remains unimplemented.

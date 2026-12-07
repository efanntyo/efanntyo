# Portfolio development roadmap

## Priority order

1. Gymflex: strict TypeScript implementations, shared store contracts, optional SQLite transactions, two-process capacity tests, retryable busy-error recovery and a one-command SQLite restart walkthrough are implemented. Optional pre-provisioned member auth and atomic cancellation ownership are now implemented. Next: credential lifecycle/identity-provider adapter and migrations beyond schema version 1; keep memory and persistent demos reproducible.
2. LMS: labeled 16-case development evaluation with recall@k and unknown-query analysis, plus a read-only localhost HTTP adapter and real-process demo, are implemented. Next: independently judged held-out questions, a pinned embedding comparison and an authenticated Laravel consumer; no Laravel application is currently published.
3. Maintenance: 30-seed paired runs, bootstrap intervals and reproducible charts include 20/40/60-job sensitivity and a separate uniform/constant/two-point repair-duration comparison (270 scenarios each), with portable full-report/baseline walkthroughs. Finite input and overflow guards now reject invalid synthetic workloads without changing historical reports (30 tests). Next: arrival-process sensitivity and an explicit preventive/reactive or priority policy comparison. Keep realized workload totals and paired uncertainty visible.
4. Expand one existing mobile/admin repository only after its backend contract and user workflow are defined.
5. Add a reproducible computer-vision research demo using a redistributable dataset after dataset rights and evaluation protocol are verified.

## Update quality

An update should add a working feature, fix a reproduced defect, improve a simulation, publish an evaluation result or clarify a real setup problem. Do not create empty commits or cosmetic changes just for activity. Keep public explanations in clear English and describe new demos as new work.

## Community contributions

**Posting restriction (5 December): automated python/cpython comments, replies and contribution PRs are paused following a maintainer request.** Read [the active restriction](COMMUNITY.md#active-posting-restriction--5-december-2026) and COMMUNITY_LOG.json posting_restrictions before community work. Do not send acknowledgements or fill a quota there; resumption requires explicit maintainer permission and human review. Preserve historical records and continue read-only feedback checks. This restriction changes posting behavior, not the existing development/review schedule.

Read the complete issue and its existing comments. Reproduce the reported behavior locally before claiming reproduction. Comment only when adding a new test case, diagnosis, verified result or actionable question. Skip duplicates and threads where no useful contribution is available. Avoid promotional links and automatic follow/unfollow behavior.

Target at least five substantive technical comments per WIB date across the existing daily sessions, normally 2/2/1. Count verified interactive-session comments too; consult COMMUNITY_LOG.json before posting. Once the daily target is reached, prioritize substantive replies and implementation work rather than extra quota messages. Follow up on upstream PR #67 and respond to maintainer feedback; submission is not acceptance. Contribution forks retain upstream structure and should be reviewed separately from original portfolio repositories.

New community topics must have a verified original creation date within the past month. Prioritize portfolio relevance and actual current activity/trend signals; total historical stars or a recent update to an old thread are insufficient. Log the thread creation date, check time in WIB and observed priority signal for future comments. Preserve historical comments.

## Measurement

Record dated, observable follower counts and repository engagement only when accessible. Compare substantive contributions and working-project adoption over time. Do not infer traffic or guarantee follower growth.

## Delivery cycle (effective 5 December 2026, Asia/Jakarta)

Continue the existing daily implementation sessions. Review outcomes every three days, starting 8 December, and use each review to select and execute the next highest-value change. Develop one new runnable repository per week. The first new repository was delivered on 5 December; the next weekly delivery target is 12 December. A new repository must contain working code, a reproducible quickstart, representative sample input/output, meaningful tests, CI and clear limitations before it is described as delivered.

The new-project track runs alongside maintenance of the three existing showcases. A deadline missed because of failed validation or blocked access remains visibly pending; an empty skeleton or a contribution fork does not count as a new showcase.

### First delivery — completed 5 December 2026

**Python Data Quality Lab**: a deterministic CSV validation and normalization CLI for synthetic industrial maintenance or inventory exports. Demonstrate schema checks, missing/duplicate records, numeric/date validation, a machine-readable error report and a repeatable clean/reject workflow. Keep raw input unchanged, make correction rules explicit and include malformed-input tests. [Version 0.1.0 is now published](https://github.com/efanntyo/python-data-quality-lab): 28 test methods plus two subprocess CLI walkthroughs passed locally and in the Python 3.11/3.12/3.13 CI matrix. This is new independent portfolio work, not a historical client delivery or a verified trending project. Numeric/date cross-field ordering with explicit IDs is now implemented and validated (36 tests and three CLI demos); [Scaling measurements](https://github.com/efanntyo/python-data-quality-lab/blob/main/docs/SCALING.md) now cover 1,000/10,000/25,000 rows with three isolated repetitions each, result hashes and time/traced-allocation boundaries; next: rejection-density and wider-record sensitivity. The validator algorithm is unchanged; the current suite contains 52 tests. The [saved-evidence walkthrough](https://github.com/efanntyo/python-data-quality-lab/blob/main/docs/VERIFYING_SCALING.md) now checks regenerated full-result hashes, every recorded run and summary arithmetic without remeasuring timings; historical performance and environment are not independently attested. See [delivery review](reviews/2026-12-05-data-quality-delivery.md).

Evaluate later candidates against actual current signals from primary sources, portfolio relevance, a concrete user problem, differentiation from existing labs and a feasible runnable milestone. Record source URLs and observation dates; historical star totals alone do not establish a trend. Possible subsequent areas are retrieval evaluation, backend integrations and computer vision, subject to that evaluation and dataset/source rights.

### Review baseline and decision rules

Before this delivery, the inventory checked on 5 December contained 12 portfolio repositories (three runnable showcases, nine planning repositories), plus one upstream contribution fork. After this delivery there are 13 portfolio repositories (four runnable showcases, nine planning repositories), plus the contribution fork. The latest returned Actions runs for [Gymflex](https://github.com/efanntyo/gymflex-server-/actions/runs/47008494307), [LMS](https://github.com/efanntyo/LMS-laravel-/actions/runs/47103195313) and [maintenance/profile](https://github.com/efanntyo/efanntyo/actions/runs/47331579542) concluded successfully. These are recorded CI results, not a fresh local test run or proof that every later commit is tested.

At each review:
- Compare the latest code/CI, runnable demos, evaluation quality, setup friction and observed adoption with the previous dated snapshot.
- Fix reproduced defects or failing checks first; then improve a weak showcase or advance the weekly delivery.
- Measure engagement only when available and keep missing data explicit. Judge usefulness and technical evidence rather than commit volume.
- Record the finding, chosen action, actual changes, validation, commit/repository URLs and the next decision in a dated review under `docs/reviews/`.
- Read current remote state before editing, coordinate through this roadmap and the activity log, and preserve concurrent changes.

### Next delivery candidate — 12 December 2026

Selected 5 December: **Webhook Failure Lab**, a distinct TypeScript backend-integration demonstration using synthetic events, explicit failure normalization, bounded retries and idempotency controls. This is a candidate, not a delivered repository or a verified trending project. The first runnable implementation now lives in [the profile incubator](../experiments/webhook-failure/README.md): a strict TypeScript dispatcher that waits for sibling handlers and preserves original rejection causes, with process-local and local SQLite per-handler completion ledgers, 46 tests, three original demos, a three-process restart walkthrough and read-only interrupted-event inspection. This is implemented incubation, not a separately delivered repository. The manual-replay demo now exposes repeated successful-handler execution; it is a verified limitation, not an idempotency feature. The optional [MemoryReplay wrapper](../experiments/webhook-failure/REPLAY_LEDGER.md) now preserves successful-handler receipts within one process, rejects content/plan conflicts and concurrent same-event attempts, and supports explicit recovery of failed work. The [SQLite adapter](../experiments/webhook-failure/SQLITE_REPLAY.md) now persists successful-handler receipts across settled-attempt restarts and reserves events across local connections/processes. The [read-only interruption walkthrough](../experiments/webhook-failure/INSPECTING_INTERRUPTION.md) now exposes committed/pending handler evidence without releasing reservations; interrupted active events remain blocked, and missing receipts do not prove missing effects. Subsequent increments add interrupted-event reconciliation, a real loopback receiver and reproducible delivery checks before the candidate is counted as delivered. Do not duplicate Python Data Quality Lab or introduce live credentials/customer payloads.

Primary-source activity checked on 5 December: [Octokit webhook issue #1216](https://github.com/octokit/webhooks.js/issues/1216), created 29 November and closed/released that day, reports primitive rejection/aggregate-error behavior; [Svix issue #2803](https://github.com/svix/svix-webhooks/issues/2803), created 11 November and updated 1 December, reports failing-endpoint bursts delaying healthy deliveries. These establish recent relevant engineering activity, not a star-growth or GitHub Trending signal. Reported upstream performance numbers are not this lab's measurements. Implement an original small protocol and fixtures; if any upstream code is adapted later, first inspect its license, pin the commit and preserve notices. Existing showcase maintenance continues alongside this track; consolidate quality/metrics on 8 December.

# Portfolio development roadmap

## Priority order

1. Gymflex: strict TypeScript implementations, shared store contracts, optional SQLite transactions, two-process capacity tests, retryable busy-error recovery and a one-command SQLite restart walkthrough are implemented. Optional pre-provisioned member auth, atomic cancellation ownership and per-token expiry (including a post-body authorization recheck) are now implemented. Trusted instance-local revocation is now implemented; its state resets on restart. Next: token issuance/rotation/durable shared revocation, identity-provider adapter and migrations beyond schema version 1; keep memory and persistent demos reproducible.
2. LMS: labeled 16-case development evaluation with recall/precision/MRR@k and unknown-query analysis, plus a read-only localhost HTTP adapter and real-process demo, are implemented. Next: independently judged held-out questions, a pinned embedding comparison and an authenticated Laravel consumer; no Laravel application is currently published.
3. Maintenance: 30-seed paired runs, bootstrap intervals and reproducible charts include 20/40/60-job sensitivity and a separate uniform/constant/two-point repair-duration comparison (270 scenarios each), with portable full-report/baseline walkthroughs. Finite input and overflow guards now reject invalid synthetic workloads without changing historical reports (30 tests). A [270-scenario arrival-pattern evaluation](../experiments/maintenance/ARRIVAL_PATTERNS.md) now preserves exact repair work/order across uniform, regular and two-burst timing (38 tests). A [180-scenario FCFS/shortest-available comparison](../experiments/maintenance/POLICIES.md) now exposes the average/long-job/maximum-wait trade-off with job-preserving traces. The [job-level walkthrough](../experiments/maintenance/VERIFYING_POLICY_TRACES.md) now exposes all verified paired jobs/raw technician timelines (55 tests at that increment). A [verified timeline](../experiments/maintenance/POLICY_TIMELINE.md) now plots the fixed seed-0 paired schedules with shared axes, all service intervals and job-16 waiting (59 tests with optional plotting dependencies). A [270-scenario aging evaluation](../experiments/maintenance/AGING.md) now tests a 60-minute oldest-waiting override against both earlier policies on identical workloads. A separate [270-scenario threshold sensitivity](../experiments/maintenance/THRESHOLDS.md) now compares 30/60/120-minute overrides with paired pointwise intervals, preserving the earlier 60-minute report. An [optional supplied-estimate API/demo](../experiments/maintenance/ESTIMATES.md) now separates dispatch estimates from actual repair work. A [270-scenario paired estimate-error evaluation](../experiments/maintenance/ESTIMATE_ERRORS.md) now covers perfect/common-double/binary-noise inputs. A [990-scenario replicated severity study](../experiments/maintenance/ESTIMATE_REPLICATIONS.md) now averages five error draws per workload at two amplitudes, using workload-level intervals. Next: more inner draws/justified hierarchical uncertainty, direct severity differences, preventive/reactive policies or broader arrival models. Keep realized workload totals and paired uncertainty visible.
4. Expand one existing mobile/admin repository only after its backend contract and user workflow are defined.
5. Add a reproducible computer-vision research demo using a redistributable dataset after dataset rights and evaluation protocol are verified.

## Update quality

An update should add a working feature, fix a reproduced defect, improve a simulation, publish an evaluation result or clarify a real setup problem. Do not create empty commits or cosmetic changes just for activity. Keep public explanations in clear English and describe new demos as new work.

## Community contributions

**Posting restriction (5 December): automated python/cpython comments, replies and contribution PRs are paused following a maintainer request.** Read [the active restriction](COMMUNITY.md#active-posting-restriction--5-december-2026) and COMMUNITY_LOG.json posting_restrictions before community work. Do not send acknowledgements or fill a quota there; resumption requires explicit maintainer permission and human review. Preserve historical records and continue read-only feedback checks. This restriction changes posting behavior, not the existing development/review schedule.

For pluggy, maintainer discussion also requires human-owned contribution PRs/benchmarks and rejects automated fork-output promotion; see the journal restriction and [source](https://github.com/pytest-dev/pluggy/issues/840#issuecomment-7144060796). This is a repository policy boundary, not an efanntyo account warning.

Read the complete issue and its existing comments. Reproduce the reported behavior locally before claiming reproduction. Comment only when adding a new test case, diagnosis, verified result or actionable question. Skip duplicates and threads where no useful contribution is available. Avoid promotional links and automatic follow/unfollow behavior.

Target at least five substantive technical comments per WIB date across the existing daily sessions, normally 2/2/1. Count verified interactive-session comments too; consult COMMUNITY_LOG.json before posting. Once the daily target is reached, prioritize substantive replies and implementation work rather than extra quota messages. Follow up on upstream PR #67 and respond to maintainer feedback; submission is not acceptance. Contribution forks retain upstream structure and should be reviewed separately from original portfolio repositories.

New community topics must have a verified original creation date within the past month. Prioritize portfolio relevance and actual current activity/trend signals; total historical stars or a recent update to an old thread are insufficient. Log the thread creation date, check time in WIB and observed priority signal for future comments. Preserve historical comments.

## Measurement

Record dated, observable follower counts and repository engagement only when accessible. Compare substantive contributions and working-project adoption over time. Do not infer traffic or guarantee follower growth.

## Delivery cycle (effective 5 December 2026, Asia/Jakarta)

Continue the existing daily implementation sessions. Review outcomes every three days, starting 8 December, and use each review to select and execute the next highest-value change. Develop one new runnable repository per week. The first new repository was delivered on 5 December and Webhook Failure Lab was delivered on 12 December. The next weekly target is 19 December; the 14 December review selected API Contract Change Lab after checking primary release activity, CV fit and portfolio gaps. Its first runnable increment is incubated here; standalone delivery remains pending. A new repository must contain working code, a reproducible quickstart, representative sample input/output, meaningful tests, CI and clear limitations before it is described as delivered.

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

### 12 December candidate — delivered; historical selection rationale follows

Selected 5 December: **Webhook Failure Lab**, a distinct TypeScript backend-integration demonstration using synthetic events, explicit failure normalization, bounded retries and idempotency controls. This is a candidate, not a delivered repository or a verified trending project. The first runnable implementation now lives in [the profile incubator](../experiments/webhook-failure/README.md): a strict TypeScript dispatcher that waits for sibling handlers and preserves original rejection causes, with process-local and local SQLite per-handler completion ledgers, 85 tests/nine walkthroughs, evidence-bound read-only reconciliation plans with no-overwrite JSON export, bounded explicitly retryable handler recovery, a real loopback HTTP partial-replay walkthrough, three original demos, a three-process restart walkthrough and read-only interrupted-event inspection. This is implemented incubation, not a separately delivered repository. The manual-replay demo now exposes repeated successful-handler execution; it is a verified limitation, not an idempotency feature. The optional [MemoryReplay wrapper](../experiments/webhook-failure/REPLAY_LEDGER.md) now preserves successful-handler receipts within one process, rejects content/plan conflicts and concurrent same-event attempts, and supports explicit recovery of failed work. The [SQLite adapter](../experiments/webhook-failure/SQLITE_REPLAY.md) now persists successful-handler receipts across settled-attempt restarts and reserves events across local connections/processes. The [read-only interruption walkthrough](../experiments/webhook-failure/INSPECTING_INTERRUPTION.md) now exposes committed/pending handler evidence without releasing reservations; interrupted active events remain blocked, and missing receipts do not prove missing effects. The [loopback HTTP receiver](../experiments/webhook-failure/HTTP_RECEIVER.md) now verifies real requests and SQLite transport restart persistence. The [bounded retry API](../experiments/webhook-failure/RETRY.md) now recovers only explicitly marked handler failures on the existing memory/SQLite ledgers; unknown/storage failures and reserved events stop. The [read-only reconciliation planner](../experiments/webhook-failure/RECONCILIATION_PLAN.md) now binds explicit per-handler observations to a row fingerprint without changing receipts or releasing reservations. Quiescence enforcement, transactional application/atomic audit and durable scheduling remain separate unfinished milestones. First standalone lab delivery requires a verified export, published repository, matching default-branch CI, working demo links and explicit recovery limitations; it must not be presented as a complete production service. Do not duplicate Python Data Quality Lab or introduce live credentials/customer payloads.

Primary-source activity checked on 5 December: [Octokit webhook issue #1216](https://github.com/octokit/webhooks.js/issues/1216), created 29 November and closed/released that day, reports primitive rejection/aggregate-error behavior; [Svix issue #2803](https://github.com/svix/svix-webhooks/issues/2803), created 11 November and updated 1 December, reports failing-endpoint bursts delaying healthy deliveries. These establish recent relevant engineering activity, not a star-growth or GitHub Trending signal. Reported upstream performance numbers are not this lab's measurements. Implement an original small protocol and fixtures; if any upstream code is adapted later, first inspect its license, pin the commit and preserve notices. Existing showcase maintenance continues alongside this track; consolidate quality/metrics on 8 December.

### Three-day review — 8 December 2026

[Verified baseline, comparison, candidate decision and implemented receiver](reviews/2026-12-08-portfolio-review.md). Keep Webhook Failure Lab as the distinct 12 December target. Four showcases remain delivered; incubation does not increase that count. Existing daily work owns community contributions; this review posts none. Next daily increments should address auditable reconciliation and bounded retry behavior without duplicating this receiver. Maintain Gymflex credential/migration work, LMS held-out evaluation and maintenance policy comparisons on the existing track.

### 9 December morning — audit and bounded retries

[Public audit and tested increment](reviews/2026-12-09-morning.md) retain four delivered showcases/nine planning repos and the separate contribution fork. The webhook retry API and self-checking memory/SQLite walkthrough are implemented; the HTTP receiver and reservation schema are unchanged. Next candidate work is audited interrupted-event reconciliation, not another retry wrapper. Existing Gymflex/LMS/maintenance milestones and the11December review/12December delivery target remain unchanged.

### 9 December midday — reconciliation plans

[Implemented read-only evidence planning and tests](reviews/2026-12-09-midday.md) extend the existing candidate. Unknown observations block a plan; explicit decisions preserve recorded successes and produce a state fingerprint. No reservation is released. Next increment should implement the separately tested quiescence/transactional apply/audit contract rather than duplicating the planner or treating its output as recovery.

### 9 December evening — usable plan export

[Implemented CLI and reproducible export walkthrough](reviews/2026-12-09-evening.md) make the existing plan available as a complete JSON review artifact, with bounded UTF-8 requests, unknown-evidence exit2 and publication to a new path only. This improves the evening demo/setup workflow without duplicating the planner or changing database state. Quiescence/fencing, transactional application, stale-state rejection and atomic audit are still the next functional milestone. The11December review,12December distinct candidate target and four-showcase count remain unchanged.

### 10 December morning — audit and reproduced FIFO defect

[Public audit and regression fix](reviews/2026-12-10-morning.md) retain four delivered showcases, nine planning repos and the separate contribution fork. The plan-export CLI now rejects a POSIX FIFO request without waiting for a writer; a failing-before/passing-after real-process test verifies unchanged artifacts. This defect takes precedence over new recovery work. Next functional work remains quiescence/fencing, transactional application, stale-state rejection and atomic audit. The 11 December review and 12 December candidate target remain unchanged; no fifth showcase is claimed.

### 10 December evening — verified maintenance timeline

[Runnable chart and validation](reviews/2026-12-10-evening.md) strengthen the existing maintenance policy demo, without adding a scheduler or changing historical measurements. The chart exposes the job-16/mean-wait trade-off and post-shift service on shared axes; a dedicated job reproduces the SVG with the pinned plotting dependency. No midday delivery is recorded in the fresh remote baseline. Keep estimated-duration/aging evaluation and the webhook quiescence/application/audit milestone pending; the 11 December review and 12 December candidate target remain unchanged.

### 11 December morning — explicit aging-policy evaluation

[Audit and tested increment](reviews/2026-12-11-morning.md) preserve the existing inventory and earlier evidence. The maintenance scheduler now has an isolated shortest-with-aging implementation and a full 30-seed/three-capacity paired evaluation against FCFS and shortest-available. Its 60-minute dispatch-priority threshold is not a waiting-time guarantee. No webhook application/reconciliation or new repository is claimed delivered; the 12 December candidate target remains visibly pending. The separate consolidated review owns quality/engagement metrics; this implementation session adds no duplicate metrics snapshot or task.

### Three-day review — 11 December 2026

[Verified comparison, metrics and delivery decision](reviews/2026-12-11-portfolio-review.md) retain the distinct Webhook Failure Lab candidate. The [pinned standalone export rehearsal](delivery/WEBHOOK_EXPORT.md) is implemented and tested in isolation, preserving source/license and generating a standalone quickstart/CI. A first lab delivery may retain blocked interrupted events and explicitly unfinished recovery; do not insert an unsafe reset or falsely label future features as done to meet the date. This clarifies the earlier overly broad pre-delivery milestone wording, not the implemented feature status. No new repository is counted until actual publication and standalone CI verification on12December. Daily work keeps existing showcase/recipient restrictions; this review posts no community comments. Next consolidated review:14December. No task/schedule changes.

### 11 December midday — Gymflex credential expiry

[Implemented and remotely verified](reviews/2026-12-11-midday.md): optional snapshotted Unix-millisecond expiry for pre-provisioned credentials, generic boundary denial and a second POST check after reading the body. Both memory and SQLite retain ownership/capacity behavior; expired credentials cannot cancel retained bookings.24 runtime tests/four walkthroughs pass. This is one credential-lifecycle increment, not an issuer, rotation/revocation service or production authentication system. The consolidated review/export rehearsal, maintenance results, other showcase tracks and12December target remain unchanged.

### 11 December evening — real CLI/manual-provisioning evidence

[Three-process SQLite walkthrough and verification](reviews/2026-12-11-evening.md) strengthen the existing Gymflex expiry setup: real environment/startup configuration, retained owner booking under an explicitly expired credential, and successful owner cancellation after a stopped-process credential replacement.27 runtime tests/five walkthroughs pass. Runtime auth/store/schema source is unchanged; no automatic issuer, live reload, overlapping rotation or revocation service is claimed. Keep the bounded webhook delivery/export plan for12December and all other showcase milestones; no new repository or schedule is created.

### Second delivery — completed 12 December 2026

**[Webhook Failure Lab](https://github.com/efanntyo/webhook-failure-lab)** is published with the original MIT license, pinned source/export manifest, standalone quickstart and matching successful default-branch CI at `baa920eeaf8a6a4dc2db5305c7e21aa6fbfc57ed`. Fresh clone verification matched 55 files; typecheck, 85 runtime tests/nine walkthroughs and the HTTP demo passed. [Full delivery/audit/limits](reviews/2026-12-12-webhook-delivery.md). Count now: five runnable showcases, nine planning repos and the separate contribution fork.

This completes the bounded-lab delivery scope agreed in the 11 December review; it does not deliver quiescence/fencing, transactional apply/atomic audit, durable scheduling, public signature/authentication or exactly-once effects. Keep those explicit future milestones. Preserve the profile incubator as a historical snapshot and maintain new webhook source only in the standalone repo. Daily/weekly work must read this delivered entry and the existing repo before acting; do not create a duplicate for the 12 December target.

The exporter verifier now validates Markdown only from its own manifest, so rechecking an already-installed export does not parse unrelated node_modules documentation. A new regression fails on the earlier verifier and all seven exporter tests pass after the fix. The source runtime is unchanged. Next weekly target: 19 December; candidate selection remains with the 14 December consolidated review. Existing showcase maintenance and schedules continue unchanged.

### 12 December midday — LMS metric coverage

Added precision@k and MRR@k with hand-ranked cutoff/padding/first-hit and denominator controls. [Review](reviews/2026-12-12-midday.md). The updated 16-case report preserves prior input hashes, source order, recall and abstention; 19 tests pass. Requested-k precision and first-source MRR limitations are explicit. This is richer development measurement, not improved ranking or independent held-out evidence. Keep independently judged evaluation/embedding/consumer milestones pending, the fifth-showcase delivery intact, and the 14 December review/19 December target unchanged.

### 12 December evening — portable evaluation walkthrough

LMS now has a [self-checking evaluation walkthrough](https://github.com/efanntyo/LMS-laravel-/blob/main/docs/VERIFYING_EVALUATION.md): actual CLI from a temporary working directory, complete report comparison and selected two-source/miss/false-positive cases. Three real-process failure/portability controls bring the suite to 22. Ranking, evaluator, labels, corpus and prior full snapshots stay unchanged. [Evidence and limits](reviews/2026-12-12-evening.md). Independent held-out judging/embedding comparison and other showcase milestones remain pending; no duplicate project or schedule change.

### 13 December morning — aging-threshold sensitivity

[Paired 30/60/120-minute evaluation](reviews/2026-12-13-morning.md) adds 270 threshold scenarios, saved trace hashes, summary/paired-seed intervals and a portable full-evidence walkthrough. Five new methods bring maintenance tests to 72. Scheduler/generator/bootstrap and previous reports/plots stay unchanged. Two-technician results show the mean/maximum/long-job trade-off; no universal optimum, individual deadline or staffing recommendation. Estimated-duration sensitivity remains pending. Keep five delivered showcases, the 14 December review/19 December candidate target and existing schedules unchanged.

### 13 December midday — reproduced LMS dataset validation defect

[Fixed and regression-tested](reviews/2026-12-13-midday.md): reject nonobject datasets/cases, boolean/float schema versions and missing/blank dataset identities before search. Four new methods bring LMS tests to 26; prior full evaluation and three demo snapshots remain identical. This corrects evaluation-input behavior, not retrieval quality or independent held-out judging. Preserve morning threshold results, five showcases and existing milestones/schedules.

### 13 December evening — verified threshold visualization

[Three-panel threshold chart](../experiments/maintenance/THRESHOLDS.md#verified-visualization) now explains the existing two-technician paired mean/maximum/long-job changes with pointwise intervals, zero references and explicit different scales. Full regenerated threshold/aging-baseline evidence is checked before SVG comparison. Three new chart controls bring local maintenance tests to 75 with plotting dependencies. No scheduler, measured report or prior plot changed; duration-estimate sensitivity remains pending. [Review](reviews/2026-12-13-evening.md). Keep five showcases and existing 14 December review/19 December target/schedules.

### 14 December morning — supplied-estimate dispatch increment

[Implemented and tested](reviews/2026-12-14-morning.md): keyword-only estimates rank arrived waiting jobs, including aged ties, while actual durations still drive service/metrics. Six new methods bring local maintenance tests to 81; omitted-estimate historical reports/plots remain byte-identical. A three-job portable walkthrough demonstrates changed waits without changing 42 actual repair minutes. This is an API/control example, not completed multi-seed estimate-error sensitivity or a forecast model. Keep paired error protocol and other showcase milestones pending. Candidate/engagement consolidation remains with the existing 14 December review,19December delivery target and schedules; no duplicate metrics snapshot/task/repository.

### Selected 14 December for 19 December — API Contract Change Lab

[Decision/comparison/metrics](reviews/2026-12-14-portfolio-review.md) · [Implemented first increment](../experiments/api-contract-change/README.md). Original Python stdlib checker of an explicit normalized flat required-field contract: removed operation, added request requirement and removed response guarantee are modeled breaking changes; additive/relaxed cases are informational under stated open-consumer assumptions. Both complete inputs are validated before deterministic findings; real CLI demo tests exit 2/exit 0 plus hashes, nine tests and dedicated CI job. This is no full OpenAPI validator or production compatibility gate. No sixth delivered repo/count change.

Next daily increments: concrete witness payloads/consumer assumptions, negative controls for unmodeled constraints, then deliberately choose an expanded schema subset or keep a precise normalized-format delivery boundary. Before 19 December delivery rehearse export/quickstart/license/provenance, create the standalone repo exactly once, verify its own default-branch CI and actual demo before changing count. Do not duplicate Data Quality/Webhook/LMS or rename a planning skeleton as delivered. Existing Gymflex lifecycle/migrations, independent held-out/embedding retrieval, maintenance paired estimate-error study and Data Quality sensitivity remain active.

Next consolidated review 17 December. Use this review's observed metrics instead of a separate Monday snapshot; do not take daily community quotas or change schedules.

### 14 December midday — concrete contract-change witnesses

[Implemented witness CLI/control walkthrough](reviews/2026-12-14-midday.md): field-presence counterexamples explain modeled added-request/removed-response guarantees, and operation-presence proof explains removed routes. Fifteen tests pass, six new methods; original checker/default report remain byte-identical. Placeholder payload values carry no type/OpenAPI/runtime validity promise. Continue unmodeled-constraint negative controls and the bounded delivery decision before export; five delivered showcases and 17 December review/19 December target unchanged.

### 14 December evening — executable acceptance boundary

[Scope walkthrough](../experiments/api-contract-change/SCOPE.md) verifies both CLIs reject four unsupported constraints on either side without a report, then demonstrates lost type information can yield zero modeled findings despite a changed acceptance rule. Eighteen candidate tests pass; original checker/witness code and prior demo outputs stay unchanged. Retain the strict normalized manifest for the first delivery rather than silently dropping constraints. Export/license/provenance rehearsal and standalone publication/own CI remain pending for 19 December. [Review](reviews/2026-12-14-evening.md). Existing showcase milestones, counts and 17 December review/schedules unchanged.

### 15 December morning — paired estimate-error evaluation

[270-scenario protocol and result](../experiments/maintenance/ESTIMATE_ERRORS.md) pair 30 fixed workloads across three capacities/models. Common-scale control preserves ordering; binary-noise two-technician mean wait rises 1.6807 minutes while long-job mean falls 2.7530. Pointwise paired intervals and the synthetic actual-duration-corruption assumptions remain explicit. Five new tests bring maintenance to 86 methods; prior scheduler/results unchanged. [Review/audit](reviews/2026-12-15-morning.md). Keep candidate export/19 December delivery, other showcase milestones and 17 December review/schedules unchanged.

### 15 December midday — contract export rehearsal

[Implemented pinned exporter](delivery/CONTRACT_EXPORT.md) preserves candidate source/test/fixtures/MIT license, adapts only Markdown command paths and generates a standalone quickstart plus Python matrix configuration. Six exporter methods pass; an isolated 22-file export passes all 18 candidate tests/three complete demo comparisons. Source pin bfd312b is candidate-byte-identical to the current morning head. No new repository or full OpenAPI support. Next inspect final export and perform actual standalone publication/own matrix verification on 19 December before changing counts. Morning maintenance study, other showcase gaps, 17 December review and schedules retained. [Review](reviews/2026-12-15-midday.md).

### 15 December evening — verified estimate-error visualization

[Three-panel chart/check](../experiments/maintenance/ESTIMATE_ERRORS.md#verified-visualization) now explains the morning study: zero common-scale control, opposite mean/long-job changes under binary noise, and a maximum-wait interval spanning zero. Full regenerated evidence is checked before deterministic SVG comparison. Three chart methods bring maintenance to 89 with optional plotting dependencies. No scheduler, measured result or earlier chart changed. Keep error-severity/replication study pending, candidate export/19 December delivery, other showcase milestones and 17 December review/schedules. [Review](reviews/2026-12-15-evening.md).

### 16 December morning — Gymflex instance-local revocation

[Implemented and validated](reviews/2026-12-16-morning.md): trusted authenticator/server methods revoke a token within the current instance; generic denial applies at admission and after POST body parsing. Retained ownership/capacity verified on memory and SQLite; 33 runtime tests, six walkthroughs and strict typechecks. Revocation is not persisted/shared and resets on a fresh instance; durable revocation/issuance/rotation/migrations remain pending. Morning public audit found successful CI on five showcase heads; planning/fork distinctions retained. Keep maintenance severity/replication, independent retrieval evaluation, Data Quality sensitivity, Webhook recovery and contract delivery 19 December/next review 17 December/schedules unchanged.

### 16 December midday — reproduced LMS evidence-ownership defect

[Fixed and regression-tested](reviews/2026-12-16-midday.md): caller-owned lesson mutations could rewrite source IDs/content/citations after BM25 indexing. Constructor/private source and detached metadata/token/result copies now preserve indexed evidence; 29 tests/four walkthroughs pass, including real HTTP/evaluation checks. Three new regressions fail on unchanged old source; prior full reports/demos, ranking and labels remain identical. Independent held-out judging/embedding comparison remain pending. Preserve morning Gymflex work, other showcase milestones, five-showcase count, 17 December review and 19 December candidate/schedules.

### 16 December evening — real-process revocation-reset walkthrough

[Two-process SQLite evidence](reviews/2026-12-16-evening.md) now verifies that the same configured token is reauthorized after a complete restart while its booking persists; an unknown-token control confirms auth remains enabled. Three new methods bring Gymflex to 36 tests/seven walkthroughs. Production auth/store/schema and previous reports stay unchanged. This demonstrates the known instance-local boundary; durable/shared revocation, issuer/rotation/migrations remain pending. Preserve midday LMS repair, all other showcase milestones, five-showcase count, 17 December review and 19 December candidate/schedules.

### 17 December morning — replicated estimate-error severity

[Implemented protocol/evidence](../experiments/maintenance/ESTIMATE_REPLICATIONS.md) covers 990 scenarios, ±25%/±50% amplitudes, five error draws per workload and paired historical perfect controls. Bootstrap units are the 30 workload-level replicate means, not 150 pooled noise rows. Five new methods bring maintenance to 94; old scheduler/reports/chart remain unchanged. [Daily review/audit](reviews/2026-12-17-morning.md). Keep separate consolidated review/metrics work on the existing 17 December track, 19 December contract delivery and schedules; no duplicate review task, candidate or repo.

### Consolidated review — 17 December 2026

[Quality/engagement comparison and decision](reviews/2026-12-17-portfolio-review.md) · [SHA/CI/metrics/source evidence](reviews/2026-12-17-portfolio-evidence.json). Five delivered showcases remain; Gymflex 36/seven demos, LMS 29/four demos and maintenance 94 now include bounded revocation/reset proof, evidence-ownership repair and paired replicated uncertainty. Data Quality 52/three and Webhook 85/nine unchanged. Public followers 0/following 1 and all 15 repos 0 stars/0 forks unchanged from 14 December; traffic/adoption unavailable, no overlapping-window arithmetic or growth promise.

Retain API Contract Change Lab for 19 December based on fresh primary contract/report activity, CV fit and differentiation. Reproduced/fixed verifier report equality accepting bool/int/float substitutions: 20 candidate methods pass, seven pre-fix failing subtests; all three old demo snapshots identical. A 23-file isolated export passes with the fixed source. Use the **post-fix committed source**, not historical bfd312b, for final export/publication/own matrix verification. Strict normalized field-presence boundary retained; no sixth delivered repo/full OpenAPI claim. Keep existing showcase gaps/daily work and schedules; next consolidated review 20 December. This review posts no community comments or quota entries.

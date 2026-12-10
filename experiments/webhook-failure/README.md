# Webhook Failure Lab — dispatcher incubation

A runnable first increment for the 12 December 2026 delivery candidate. This lives temporarily in the profile repository; it is **not a fifth delivered showcase repository**, a full webhook server or historical client work. All event data is synthetic.

## Quickstart

Requires Node 24 or newer. Runtime uses native TypeScript type stripping; no build or runtime dependency is needed for the demo.

```sh
git clone https://github.com/efanntyo/efanntyo.git
cd efanntyo/experiments/webhook-failure
node demo.mjs
```

The demo checks its outcomes before printing `status: "PASS"`. Two successful handlers complete even though sibling handlers fail. The report lists `null-rejection` and `known-error`, with `nullCausePreserved`, `errorIdentityPreserved` and `successControl` all true. [Complete actual output](demo-output.json).

To install the pinned development compiler/types and reproduce all checks:

```sh
npm ci --ignore-scripts
npm run verify
```

`verify` runs strict TypeScript checking, **85 Node tests and nine walkthroughs**: the three original demos whose stdout byte-matches committed outputs, SQLite restart, interrupted-process evidence, loopback HTTP, bounded retries, read-only reconciliation planning and full plan-file export. Walkthroughs use module-relative paths and bounded child-process timeouts. The CI job uses the same lockfile and command. Registry access is needed only to install development dependencies.

## Inspect the replay limitation

```sh
node demo-replay.mjs
```

The first dispatch fails its notification handler. Explicitly replaying the same event succeeds, but the audit handler has now executed twice. This is a checked demonstration of the current missing idempotency behavior, not an automatic-retry feature. [Walkthrough, actual counters and failure drills](VERIFYING_REPLAY.md).

## Dispatch contract

`dispatch(event, handlers)` resolves when every handler succeeds. Otherwise, it rejects once, after all handlers settle, with a `DispatchFailure` extending `AggregateError`.

| Behavior | Contract |
| --- | --- |
| Identity | Event id/type and handler IDs must be nonempty, unpadded strings; handler IDs must be unique |
| Invocation | Registration order, independent Promise callbacks; synchronous throws cannot prevent later handlers starting |
| Reporting | Failure list is in registration order, regardless of completion order |
| Primitive rejection | Wrapped in Error with the original value in `cause` and `failures[].reason` |
| Existing Error | Exact object identity retained, including frozen Errors; never annotated |
| Other object/function | Wrapped without invoking its string coercion or reading a message getter; original retained as cause |
| Context | Event metadata, handler descriptors and callback envelope are copied before callbacks; descriptor arrays/envelope are frozen |
| Payload | Shared reference, not deep cloned/frozen; use trusted local callbacks and immutable payload conventions |
| Repeated event | Runs handlers again; the raw dispatcher does not consult a receipt store |

```mermaid
flowchart TD
    A["Validate and snapshot"] --> B["Schedule every handler"]
    B --> C["Wait for all settlements"]
    C --> D{"Any failure?"}
    D -->|Yes| E["Aggregate with original causes"]
    D -->|No| F["Resolve"]
```

A wait-all policy produces a complete failure report but cannot terminate a handler that never settles. Callback execution is concurrent cooperative JavaScript, not worker isolation. Error payloads remain local; a future HTTP adapter must define safe redaction. The raw dispatcher has no deduplication. An optional process-local completion ledger is now available; see below. The raw dispatcher has no network transport, authentication, signatures, automatic delivery retries, cancellation or production throughput claim. The optional loopback adapter is described below. Optional local SQLite receipts are described below. Proxies/hostile callbacks are outside the local trusted-callback contract.

## Optional process-local replay

```sh
node demo-ledger.mjs
```

`MemoryReplay` skips handlers already recorded as successful, retries failed handlers on an explicit replay, rejects changed event content/plans and prevents same-event overlap in one process. In the demo, audit executes once and notification twice; a third delivery executes neither. [Contract, actual counts, conflict/capacity errors and crash limits](REPLAY_LEDGER.md). This is in-memory suppression, not durable exactly-once execution.

## Original work and primary-source context

Efanntyo implemented this dispatcher, tests and synthetic walkthrough from scratch. The protocol is intentionally smaller than a real webhook SDK. No upstream implementation is bundled or adapted. The repository MIT license applies to original source.

The problem selection was informed by recent [Octokit issue #1216](https://github.com/octokit/webhooks.js/issues/1216) and [Svix issue #2803](https://github.com/svix/svix-webhooks/issues/2803), checked on 5 December. Their reported results are upstream observations, not measurements of this lab; neither establishes a verified popularity trend. This implementation preserves failure context separately instead of attaching metadata to user-thrown objects.

Development-only dependency licenses: TypeScript 5.9.3 (Apache-2.0), @types/node 24.10.1 and undici-types 7.16.0 (MIT). Versions, registry URLs and integrity hashes are in package-lock.json; no dependency source is vendored. Verify future upstream adaptations separately with source pins/notices.

## Measured increment and next step

5 December 2026, Node 24.22.3/Linux: strict typecheck, all 12 runtime tests and demo subprocess comparison passed. Tests include every primitive kind, frozen Error identity, object coercion, sync/async/thenable failures, deterministic gate-based completion, registration/event mutation, invalid input and repeated-event controls. These small correctness cases are not load measurements.

The evening increment adds an actual manual-replay limitation demo and three verifier regressions (15 tests in the configured full suite). [Evidence and contract decisions](VERIFYING_REPLAY.md). On 6 December, 13 replay tests and a third walkthrough add a bounded in-memory per-handler completion ledger. [Replay contract](REPLAY_LEDGER.md). On 7 December, the optional SQLite adapter adds persisted receipts, exclusive event reservations, interrupted-event blocking and a three-process restart walkthrough (38 tests total). [Persistent contract and failure boundaries](SQLITE_REPLAY.md). The loopback receiver and bounded opt-in retry wrapper are now implemented; next: interrupted-event reconciliation and durable scheduling. Move the complete candidate into its own repository only after the intended delivery checklist passes; do not count this incubator as a new weekly repository delivery. Data Quality Lab and existing showcases remain separate.

## Optional local SQLite receipts

Run `node demo-sqlite.mjs` to verify partial recovery across three fresh processes using temporary synthetic files. Audit remains at one call; notification reaches two; the completed duplicate runs neither handler. [Quickstart, API, reservation semantics, storage-failure controls and limits](SQLITE_REPLAY.md). An interrupted active event is deliberately blocked; external effects and receipt writes are not one transaction.

## Inspect interrupted work

Run `node demo-interruption.mjs` for an intentional child-process exit after a synthetic effect but before its success receipt. The read-only inspector exposes the remaining reservation, replay stays blocked with zero callbacks, and database bytes remain unchanged. [Expected evidence, API and safe interpretation](INSPECTING_INTERRUPTION.md). Pending receipts do not prove an effect was absent; no automatic reset is implemented.

## Loopback HTTP transport

Run `npm run demo:http` for actual synthetic POST requests, partial replay, completed-duplicate suppression and payload conflicts. [Protocol, status mapping, setup and limitations](HTTP_RECEIVER.md). The HTTP transport increment passed 54 tests; SQLite transport persistence is also tested. No public endpoint or automatic interrupted-event recovery is provided.

## Bounded opt-in retry workflow

Run `npm run demo:retry` for both memory and SQLite ledgers. Explicitly marked temporary handler failures recover within a finite attempt/backoff budget; successful handlers remain suppressed. Unknown/permanent/storage failures and interrupted reservations stop without automatic replay. [API, measured counts, cancellation, persistence/HTTP boundaries and limits](RETRY.md). The morning retry increment passed 68 tests and seven walkthroughs; the read-only reconciliation-planning increment is described below.

## Evidence-based reconciliation plans

Run `npm run demo:reconcile-plan` for a real interrupted-child example: unknown evidence blocks the plan; explicit synthetic evidence produces a fingerprint-bound proposal. The database stays byte-identical, its reservation remains active and replay is still refused. [API, decision rules, actual output and boundaries](RECONCILIATION_PLAN.md). The planning increment passed 76 tests and eight walkthroughs; the current full-suite count is above. This is read-only planning; transactional application, quiescence enforcement and atomic audit remain pending.

## Export plans as review artifacts

Run `npm run demo:reconcile-cli` for a real interrupted-child workflow that exports a complete evidence/fingerprint plan to a new JSON file. Existing destinations remain intact, two competing exporters have one winner, and unknown evidence exports a blocked artifact with exit2. [CLI quickstart, request example, stdout/file modes and publication limits](EXPORTING_RECONCILIATION_PLANS.md). The database stays unchanged and reserved; this CLI does not apply recovery.

The [10 December FIFO correction](EXPORTING_RECONCILIATION_PLANS.md#10-december-correction-fifo-requests-fail-promptly-on-posix) prevents a request named pipe without a writer from blocking before validation on POSIX. The regression fails before the fix and now confirms exit1 without artifact changes. Recovery application remains pending.

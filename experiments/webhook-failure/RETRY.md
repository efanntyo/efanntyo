# Explicitly retryable handler failures

## Try the bounded workflow

Node24 is required. From this lab directory:

```sh
npm run demo:retry
npm ci --ignore-scripts
npm run verify
```

The demo itself uses only bundled Node modules; the install is for the pinned compiler/types in the complete validation. The [self-checking walkthrough](demo-retry.mjs) exercises both MemoryReplay and SqliteReplay with isolated synthetic events. Audit succeeds once, notification explicitly fails twice and succeeds on attempt3, and a completed duplicate runs neither handler. A second event exhausts a two-attempt budget. SQLite is closed and its temporary directory removed, including on failure. [Exact expected JSON](demo-retry-output.json).

| Adapter | Recovery attempts | Audit calls | Notification calls | Completed-duplicate attempts |
| --- | ---: | ---: | ---: | ---: |
| Memory | 3 | 1 | 3 | 1, zero callbacks |
| Local SQLite | 3 | 1 | 3 | 1, zero callbacks |

These are correctness counts on synthetic callbacks, not throughput or production-delivery measurements.

## Contract

Import `deliverWithRetry` and `RetryableHandlerFailure` from `src/retry.mts`. Supply a compatible completion ledger, event, stable handler plan and optional configuration:

```js
const outcome = await deliverWithRetry(ledger, event, [
  { id: 'audit:v1', async run(e) { /* trusted synthetic audit work */ } },
  { id: 'notify:v1', async run(e) {
    // Throw only when another attempt is acceptable for this handler's effects.
    if (temporarySyntheticOutage) throw new RetryableHandlerFailure('temporarily unavailable');
  } },
], { maxAttempts: 3, delaysMs: [10, 20], signal });
```

The example is an API sketch; the complete runnable demo defines all fixtures. A result contains `attempts`, actual completed backoff delays and the final ledger `result` (`executed`/`skipped`). The final result describes the **last attempt**, not cumulative handler execution. Result metadata/delay arrays are frozen. Event JSON, ordered registration plan and delay array are snapshotted before work, so caller mutation cannot change a later attempt's identity or policy.

Retry is allowed only when a settled `DispatchFailure` has at least one failure and **every failure's original reason** is an instance of `RetryableHandlerFailure`. No message/status matching, generic Error retry or broad catch-and-continue. Primitive failures and mixed transient/permanent failures stop immediately. `ReplayBusy`, `ReplayConflict`, `ReplayCapacity`, validation failures and unexpected internal/storage errors propagate without automatic replay.

SQLite receipt recording can fail after an external effect. Such failures are aggregated by the existing dispatcher but carry an ordinary storage error, not the explicit application marker, so this wrapper does not automatically repeat the effect. Marking an application failure retryable remains the trusted handler author's responsibility; an effect followed by a marked rejection can still repeat. No exactly-once guarantee is added.

## Budgets and cancellation

- `maxAttempts`: integer1–10, including the initial call; default3.
- `delaysMs`: exactly `maxAttempts-1` finite safe integers, each0–60,000ms; total at most300,000ms. Invalid/null/sparse arrays fail before ledger mutation.
- Default delays: `min(1000, 10 * 2**retryIndex)` milliseconds, starting with10; the default three-attempt plan is `[10,20]`.
- Exhausting an explicitly retryable failure throws `RetryExhausted` with the exact attempt count and last `DispatchFailure` as `cause`. Original handler reasons/context remain in that aggregate. Other failures retain their original error identity.
- An optional AbortSignal stops a not-yet-started attempt or pending backoff. It **cannot terminate an in-flight handler**. The current ledger attempt settles and records its successful receipts first. If it succeeds, that success is returned even if the signal was aborted in flight; if it fails after abort, no later attempt starts. Pre-attempt checks can throw the signal's reason; timer cancellation uses Node's AbortError.

The attempt/backoff budget does not bound callback runtime, database busy waits or total wall-clock duration. A callback that never settles still blocks. Reservations apply per ledger attempt and are released while waiting; another caller can act between attempts. A Busy result from that caller stops this invocation rather than adding a second retry loop. The budget is local to one invocation, not a global delivery count across callers.

## Persistence and transport boundaries

Existing SQLite receipts survive as before. Timers, remaining budgets and retry history are **not durably scheduled**; process restart starts a new explicit invocation. Reserved interrupted events still throw ReplayBusy and are never reset or taken over by this wrapper. Auditable reconciliation remains pending. No database schema, original dispatcher, ledger ownership rule or external payload format changed.

This increment adds the ledger-level API and CLI walkthrough. The existing HTTP receiver still performs one ledger delivery per request unless a caller deliberately composes another adapter; HTTP response mappings and public endpoint authentication are unchanged. No durable job queue, automatic HTTP retry header, jitter, handler deadline, distributed lease or production-readiness claim is included.

## Verification and original work

Node24.22.3/Linux: strict typecheck, **68 webhook tests** and all seven walkthroughs passed. Fourteen new methods cover both real ledger adapters, successful-handler suppression, bounded exhaustion/cause, primitive/mixed/unknown failures, busy/conflict/capacity passthrough, injected real SQLite receipt-write failure, cancellation before work/during timer/after in-flight failure or success, input/configuration snapshots, invalid budgets, preserved SQLite reservation and the actual demo process from another working directory.

Implementation and synthetic fixtures are original Efanntyo portfolio work under the repository MIT license; no upstream retry implementation or client data was copied. Existing contribution/third-party notices remain applicable. This is incremental incubation for the12December candidate, not a fifth delivered repository or a complete application release.

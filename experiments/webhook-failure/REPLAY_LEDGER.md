# Process-local completion receipts

This original increment adds `MemoryReplay` alongside the existing raw dispatcher. It uses synthetic data and an in-memory ledger; it is not a durable webhook service or an exactly-once guarantee.

## Try it

Requires Node 24 or newer, no installation for the walkthrough:

```sh
node demo-ledger.mjs
node verify-demo.mjs
```

From the repository root use `node experiments/webhook-failure/demo-ledger.mjs`. [Actual complete output](demo-ledger-output.json).

| Attempt | Executed | Skipped | Cumulative audit / notification calls |
| --- | --- | --- | --- |
| First | audit:v1, notification:v1 (fails) | none | 1 / 1 |
| Explicit recovery | notification:v1 | audit:v1 | 1 / 2 |
| Completed duplicate | none | audit:v1, notification:v1 | 1 / 2 |

The raw-dispatch [manual replay baseline](VERIFYING_REPLAY.md) still reruns audit and reaches 2/2. The new wrapper preserves completion receipts only within the same ledger instance. It does not automatically schedule retries.

## API and identity contract

```typescript
import { MemoryReplay } from './src/replay.mts';
const ledger = new MemoryReplay(1000);
const result = await ledger.deliver(event, handlers);
// { executed: ['notification:v1'], skipped: ['audit:v1'] } on the demo's recovery
```

An event ID binds to its type, a deterministic JSON payload snapshot, and the **ordered handler IDs** on its first valid delivery, even if every handler fails. Type/payload/handler-plan conflicts reject before invoking callbacks. This prevents silently treating a different event or changed handler plan as a completed duplicate. Same event ID and equivalent object key order reuse the receipt; array order remains significant. Handler function code is not fingerprinted: handler IDs must name a stable operation/version, and a changed implementation is not detected automatically.

Supported payloads are finite JSON values with dense arrays and plain enumerable string-keyed objects. Object keys are ordered deterministically; JSON numeric serialization treats -0 as 0. Undefined, nonfinite numbers, bigint, functions, symbols, cyclic references, accessors, nonenumerable object properties, array holes/extra properties and custom object prototypes reject without invoking a handler or consuming a ledger slot. Shared noncyclic subobjects are supported. Null-prototype object copies and arrays are deeply frozen before callbacks. This wrapper has a stricter payload contract than the raw dispatcher's shared unknown payload. Inputs and callbacks are trusted local code, not a sandbox for hostile proxies.

A handler is marked completed only after its return/thenable fulfills. Every pending sibling still settles before an aggregate error is returned. Successful siblings retain completion receipts when another handler fails. Error identities and rejection causes retain the dispatcher's behavior. A successful delivery returns frozen executed/skipped arrays in registration order; on failure it throws the existing DispatchFailure, not a success report.

| Error class | Meaning | Retry implication |
| --- | --- | --- |
| DispatchFailure | One or more handlers failed | Explicit replay retries only handlers without success receipts |
| ReplayBusy | Same event already active in this ledger | Wait for the active caller to settle; no concurrent callbacks start |
| ReplayConflict | ID reused with changed type/payload/ordered handler IDs | Correct the caller's event identity; retrying unchanged input does not resolve it |
| ReplayCapacity | New event exceeds configured maximum retained events | Existing receipts are retained; duplicates of known events still work |
| TypeError | Invalid event, registrations, payload or capacity | Fix input first; no new receipt is consumed |

Use `instanceof` to discriminate exported errors. The ledger reserves an event synchronously before its first await, preventing overlapping attempts within one JS process. A finally block releases the active reservation after all pending handlers settle, including failures. Other event IDs may progress concurrently. The default capacity is 1000 events; it must be a positive safe integer. There is no implicit eviction, expiration or clear operation that could silently re-enable completed work.

```mermaid
flowchart TD
    A["Validate and copy JSON"] --> B{"Existing receipt?"}
    B -->|No| C["Reserve bounded ledger entry"]
    B -->|Yes| D["Check signature, plan and active state"]
    C --> E["Run handlers without success receipts"]
    D --> E
    E --> F["Record each fulfilled handler"]
    F --> G["Wait for siblings; release reservation"]
```

Conflicting, busy or capacity-exhausted deliveries reject before the execution step.

## Limits that remain

- A new ledger instance, process restart or another process loses/does not share receipts. `MemoryReplay` does not use a database or share state. The separate [SqliteReplay adapter](SQLITE_REPLAY.md) now offers local persisted receipts and reservations, with explicit interrupted-event limits.
- A handler can perform an external side effect and then throw or the process can stop before its success is recorded. Replaying that handler can duplicate the effect; a test deliberately demonstrates this. An external side effect and the in-memory receipt are not one transaction.
- An unresolved handler keeps the event active indefinitely. There is no timeout/cancellation policy; an expiry must not introduce overlapping work without an explicit design.
- Capacity bounds the number of retained events, not payload bytes, handler counts or callback runtime. This is a modest local demonstration with no throughput or production-readiness claim.

The separate [SQLite increment](SQLITE_REPLAY.md) implements persistent receipts without changing these in-memory guarantees. Interrupted-event reconciliation and the HTTP receiver remain pending. Preserve the raw replay baseline for comparison.

## Validation and authorship

6 December 2026, Node 24.22.3/Linux: 13 new replay tests cover partial recovery, completed duplicates, canonical object order, type/payload/plan conflicts, gated concurrent deliveries, independent events, sibling completion, input immutability, invalid JSON, capacity, fresh ledgers and the side-effect-after-error limitation. The complete suite contains 28 tests (12 dispatcher, 13 replay, 3 walkthrough), plus strict typecheck and three actual demo snapshot comparisons. Run `npm ci --ignore-scripts` then `npm run verify`. Dependencies and licenses are unchanged; no upstream implementation was copied. This is new independent portfolio code by Efanntyo.

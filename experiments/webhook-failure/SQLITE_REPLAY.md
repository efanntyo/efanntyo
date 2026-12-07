# Local SQLite completion receipts

This original increment adds `SqliteReplay` alongside `MemoryReplay` and the raw dispatcher. Successful-handler receipts survive closing and reopening the database, including in a fresh process. An unfinished active event remains blocked after a process interruption. This is a synthetic local demonstration, not an exactly-once service or a completed weekly repository delivery.

## Try the restart workflow

Requires Node 24+ with built-in `node:sqlite`; no runtime package installation or external service:

```sh
node experiments/webhook-failure/demo-sqlite.mjs
```

The command works from the repository root; an absolute script path also works from another directory. It creates temporary receipt/counter files, starts **three separate Node processes**, checks each result, and removes the files. Expected stdout:

```text
{"phase":"first","failed":["notify:v1"],"effects":{"audit":1,"notify":1}}
{"phase":"recover","executed":["notify:v1"],"skipped":["audit:v1"],"effects":{"audit":1,"notify":2}}
{"phase":"duplicate","executed":[],"skipped":["audit:v1","notify:v1"],"effects":{"audit":1,"notify":2}}
PASS: three fresh processes preserve completed-handler receipts; temporary files removed
```

The notification intentionally fails on the first attempt. Audit's receipt persists; only notification runs after restart. A third process runs neither handler. Counters are synthetic side effects, not external deliveries. Node versions may emit an experimental SQLite warning on stderr; stdout assertions do not suppress a nonzero child exit or malformed result.

## API and storage decisions

```typescript
import { SqliteReplay } from './src/sqlite-replay.mts';
const ledger = new SqliteReplay('/existing/local/directory/receipts.sqlite', 1000);
try {
  await ledger.deliver(event, handlers);
} finally {
  ledger.close();
}
```

Use a new database file in an existing directory. The adapter initializes only an empty unmarked database; an unrelated database or unsupported application/schema version is refused. Existing bytes are preserved by the rejection test. Schema version 1 uses application ID `0x57484c31`; no migration is implemented. Database contents and callbacks are trusted local input. Do not point the demo at operational data, alter active rows manually or share the file over a network filesystem.

Identity/payload validation is shared with [MemoryReplay](REPLAY_LEDGER.md): same event ID binds canonical finite JSON content, type and **ordered versioned handler IDs**. The callback receives a deeply frozen copy. Handler code itself is not fingerprinted. A type/payload/plan mismatch raises `ReplayConflict` before callbacks. Invalid JSON consumes no slot. Default capacity is 1,000 retained event IDs; each writer must be configured consistently. Existing receipts are never evicted automatically; capacity is not a bound on payload bytes, database size or handler runtime.

| Step | Persistent behavior |
| --- | --- |
| Reserve event | Short `BEGIN IMMEDIATE` transaction checks identity/capacity and records a fresh owner token with active=1 |
| Invoke pending handlers | No SQL transaction is held across callback awaits; fulfilled receipts determine what is skipped |
| Record each fulfillment | Separate short transaction records its handler ID only while the event's owner token still matches |
| Settle every sibling | Dispatch waits for all callbacks and receipt writes, preserving successful siblings despite another failure |
| Release | Owner-qualified update clears active/owner after settlement; local `close()` refuses active deliveries |

Two connections/processes using this adapter cannot execute the same active event concurrently. `ReplayBusy` applies both to a currently executing event and a reservation left by an interrupted process. A one-second SQLite busy timeout concerns short database lock contention; it is **not** an event timeout or lease. Lock errors propagate, with no automatic storage retry. Different events can run concurrently outside SQL transactions, but writes serialize through SQLite. There is no throughput or distributed-lock benchmark claim.

The adapter requests SQLite `synchronous=FULL`; the tests establish process-reopen behavior, not power-loss, disk-controller or filesystem durability guarantees. Node's [SQLite API documentation](https://nodejs.org/api/sqlite.html) is the runtime reference; the code uses `DatabaseSync`, prepared statements and bound values. No SQLite or third-party queue implementation is copied into the repository.

## Recovery and failure boundary

After a **settled failed attempt**, replay with the same event/plan runs only handlers without committed success receipts. After closing/reopening, completed duplicates still skip every handler. Raw dispatcher and in-memory examples remain unchanged for comparison.

If a process stops while active, this increment has **no automatic reset, expiry, takeover or reconciliation API**. It returns `ReplayBusy` even after restart. A recovery design must determine which side effects actually occurred before permitting another owner. Blindly clearing active or expiring a lease can overlap a live worker or duplicate an external effect; this demo does neither.

A handler may perform its effect and then reject, or receipt persistence may fail after its effect. Replay can repeat that effect. SQL receipt failures appear in the existing `DispatchFailure` wrapper; a failure releasing the reservation may instead propagate a storage error. Neither case is a successful delivery. One test injects a SQL-trigger write failure, checks that no false completion is recorded, and demonstrates the repeated effect after repair. This is an injected SQL fault, not an actual full-disk test. External effects and the receipt are not one atomic transaction.

## Validation and scope

At the midday increment on 7 December 2026, Node 24.22.3/Linux: locked development installation, strict TypeScript check and all **38 tests** pass. Ten new tests cover actual process restarts, same-event exclusion across connections and a child process, refusal to close active work, forced process interruption, persistent conflicts/capacity, invalid payloads, sibling success, repeated failed effects, unrelated schema preservation, malformed stored receipts and injected receipt-write failure. The three historical demo outputs still byte-match; the new restart walkthrough also runs in `npm run verify` and CI.

The new tests intentionally demonstrate ambiguous-effect limits. They do not establish a production receiver, authentication/signatures, automatic retry scheduling, global distributed coordination, complete crash recovery or arbitrary schema migration. Efanntyo implemented the adapter, tests and demos as new independent portfolio work using synthetic events. Original repository MIT terms and pinned development dependency licenses are unchanged. Next: a reviewed interrupted-event reconciliation contract, then the loopback receiver and delivery checklist.

## Read-only interruption evidence — evening increment

The [interruption walkthrough](INSPECTING_INTERRUPTION.md) now pairs a read-only receipt inspection with an actual stopped child and independent synthetic effect counters. Notification can have an effect without a success receipt; replay remains blocked. Eight additional tests bring the current suite to 46. Writer reservation behavior and schema remain unchanged; no reconciliation/reset operation is added.

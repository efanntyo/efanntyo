# Loopback HTTP receiver

Run from this lab directory with Node 24 after `npm ci --ignore-scripts`:

```sh
npm run demo:http
npm run verify
```

The walkthrough starts a real server on `127.0.0.1` at an OS-assigned port, sends four synthetic requests, checks full response bodies and closes the listener. Expected statuses: `[503, 200, 200, 409]`; effects: `audit=1, notify=2`. The first notification fails; explicit replay executes only notification; a completed duplicate executes nothing; changed payload conflicts. No external service or credential is required.

## API and boundaries

Import `startReceiver` from `src/http-receiver.mts`. Pass trusted local handlers, optionally a `MemoryReplay` or `SqliteReplay`, and optionally a positive maximum body size in bytes (default 16,384). The result contains `server` and the `/events` URL. Close the server before closing an injected SQLite ledger; the caller owns that ledger. Registration is snapshotted before listening. SQLite retains its existing reservation and interrupted-event rules.

`POST /events` requires `application/json` (optional charset parameter), uncompressed UTF-8 and exactly `id`, `type`, `payload` keys. Existing canonical JSON/identifier validation applies. Limits count incoming bytes, including multibyte text; excess input is rejected before delivery. No payload/rejection message/stack is included in errors.

| Status | Meaning |
| --- | --- |
| 200 | Settled success: ordered executed/skipped handler IDs |
| 400 | Invalid UTF-8, JSON or event envelope |
| 404 / 405 | Unknown exact route / unsupported method |
| 409 | Content/plan conflict or active/interrupted event reservation |
| 413 / 415 | Oversized input / unsupported content type or encoding |
| 503 | Failed handlers (IDs only) or full ledger |
| 500 | Unexpected internal failure, redacted |

This is an original synthetic transport protocol, not a GitHub/Svix-compatible public endpoint. Binding is fixed to IPv4 loopback. No signatures, authentication, public exposure, automatic retry scheduler, handler timeout, total-concurrency limit or production capacity guarantee is provided. Five-second HTTP header/request settings concern incoming requests, not callback deadlines. A handler that never settles can keep delivery/shutdown pending. Loopback is not a trust boundary against other local programs. A 503 is not proof that no effect occurred, and replay after an effect followed by rejection can repeat that effect. The demo uses memory receipts; the SQLite transport test separately proves receipts across ledger/listener restart. Interrupted reservations remain blocked; this adapter never resets or takes them over.

## Validation

Eight HTTP test methods exercise real sockets: full partial-replay bodies and effect counts, duplicate suppression/conflict, malformed/oversized/multibyte/encoded input (including an unfinished chunked upload) without callbacks or capacity consumption, concurrent same-event blocking, redacted internal errors and unknown routes, startup validation, SQLite reopen and a demo subprocess launched from another directory. Full lab suite: 54 tests. TypeScript also enables `erasableSyntaxOnly` to align compiler acceptance with Node's strip-only runtime. Small synthetic correctness checks do not measure throughput or establish exactly-once delivery.

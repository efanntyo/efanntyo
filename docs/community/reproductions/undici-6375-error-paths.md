# Undici 6375: distinct WebSocket error-path controls

Checked **21 December 2026 (WIB)**. Original local harness: [script](undici-6375-error-paths.cjs), [observed output](undici-6375-error-paths.json). It uses an unmodified official Undici checkout and synthetic loopback frames; no dependency implementation is copied into this portfolio.

[Issue 6375](https://github.com/nodejs/undici/issues/6375), created 11 December 2026 at 15:45:01 UTC, reports a message after a UTF-8 failure and says other failure paths were not tested. Current `v6.x` pin: [`9be89b8070bb8ea787016f866dbaf767406bfae1`](https://github.com/nodejs/undici/tree/9be89b8070bb8ea787016f866dbaf767406bfae1), package 6.29.2. Read current contributor guide and MIT license. [Related PR 6415](https://github.com/nodejs/undici/pull/6415) already proposes a backport; its body and available review were read. No competing PR, acceptance or tested-fix claim.

## Reproduce

Clone the official source into a separate directory and select the exact pin:

```sh
git clone --branch v6.x https://github.com/nodejs/undici.git /tmp/undici-6375-source
git -C /tmp/undici-6375-source checkout 9be89b8070bb8ea787016f866dbaf767406bfae1
node docs/community/reproductions/undici-6375-error-paths.cjs /tmp/undici-6375-source
```

Actually executed on **Node 24.24.0/Linux**; this revision has no production npm dependencies for the used entry point. The initial npm-ci attempt was made in the wrong scratch directory and failed before installation; a second attempt in the checkout found no lockfile. The subsequent script-disabled production-only install required no packages. These setup attempts are not counted as reproduction runs or changes to this portfolio's dependencies. No upstream source file or user contribution fork is modified.

The harness waits for the client's `open` event, then writes `m1`, the failing frame and `m2` in one server socket write. Each case runs three times with complete event-array assertions (**12 runs / four distinct cases**). Owned sockets/servers close afterward; the timer only bounds failure, not the ordering of normal writes. One socket write is not a guarantee of TCP read boundaries on every platform, so results apply to this local tested environment.

| Failing frame | Observed after message m1, all three repetitions |
| --- | --- |
| Text payload `ff` | error, **message m2**, close 1006 |
| Reserved opcode 3: `83 01 78` | error, close 1006 |
| Unnegotiated RSV1: `c1 01 78` | error, close 1006 |
| Close code 999: `88 02 03 e7` | error, close 1006 |

The observed leak is not shared by these three parser-validation controls. They add concrete regression boundaries to the existing UTF-8 report; this is not a conclusion about every error path. No compressed/fragmented case or proposed fix was tested. `receiver.js` and `util.js` were inspected at the exact source pin.

[Published comment](https://github.com/nodejs/undici/issues/6375#issuecomment-7898323802), **21 December 08:08:47 WIB**, author efanntyo. Integration first returned 403 Resource not accessible by integration; the verified efanntyo browser published once, then UI permalink/body and connector readback confirmed it. AI-assistance disclosure is included. Current relevant issue/PR work is an activity signal, not verified Trending or star growth. No promotion, star/follow request or duplicate issue reply.

The harness/documentation are original Efanntyo MIT-licensed synthetic test work, separate from Undici's retained MIT source and contributors. It is not an upstream contribution PR, merged work, full Undici suite or client delivery.

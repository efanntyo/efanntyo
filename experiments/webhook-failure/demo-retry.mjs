import assert from 'node:assert/strict';
import { mkdtempSync, rmSync, existsSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { MemoryReplay } from './src/replay.mts';
import { SqliteReplay } from './src/sqlite-replay.mts';
import { DispatchFailure } from './src/dispatch.mts';
import { deliverWithRetry, RetryableHandlerFailure, RetryExhausted } from './src/retry.mts';
const root = mkdtempSync(join(tmpdir(), 'bounded-retry-demo-'));
const modes = [];
try {
  for (const mode of ['memory', 'sqlite']) {
    const ledger = mode === 'memory' ? new MemoryReplay() : new SqliteReplay(join(root, 'receipts.db'));
    try {
      const effects = { audit: 0, notify: 0 };
      const event = { id: 'synthetic-retry', type: 'inventory.updated', payload: { quantity: 2 } };
      const handlers = [{ id: 'audit', run() { effects.audit++; } },
        { id: 'notify', run() { if (++effects.notify < 3) throw new RetryableHandlerFailure('synthetic temporary outage'); } }];
      const recovered = await deliverWithRetry(ledger, event, handlers, { delaysMs: [1, 2] });
      const duplicate = await deliverWithRetry(ledger, event, handlers);
      assert.deepEqual(recovered, { attempts: 3, delaysMs: [1, 2], result: { executed: ['notify'], skipped: ['audit'] } });
      assert.deepEqual(duplicate, { attempts: 1, delaysMs: [], result: { executed: [], skipped: ['audit', 'notify'] } });
      assert.deepEqual(effects, { audit: 1, notify: 3 });
      let failures = 0, exhausted = false;
      try {
        await deliverWithRetry(ledger, { ...event, id: 'synthetic-exhausted' }, [{ id: 'always-fails', run() { failures++; throw new RetryableHandlerFailure('still unavailable'); } }], { maxAttempts: 2, delaysMs: [0] });
      } catch (error) {
        assert.equal(error instanceof RetryExhausted, true);
        assert.equal(error.cause instanceof DispatchFailure, true);
        assert.equal(error.attempts, 2); exhausted = true;
      }
      assert.equal(exhausted, true); assert.equal(failures, 2);
      modes.push({ mode, recovered, duplicate, effects, exhaustedAttempts: failures });
    } finally { if (ledger instanceof SqliteReplay) ledger.close(); }
  }
} finally { rmSync(root, { recursive: true, force: true }); }
assert.equal(existsSync(root), false);
console.log(JSON.stringify({ checks_passed: true, synthetic: true, modes, temporary_directory_removed: true }, null, 2));

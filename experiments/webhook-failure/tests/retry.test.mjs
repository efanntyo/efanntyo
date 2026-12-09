import test from 'node:test';
import assert from 'node:assert/strict';
import { mkdtempSync, rmSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { DatabaseSync } from 'node:sqlite';
import { MemoryReplay, ReplayBusy, ReplayCapacity, ReplayConflict } from '../src/replay.mts';
import { SqliteReplay } from '../src/sqlite-replay.mts';
import { DispatchFailure } from '../src/dispatch.mts';
import { deliverWithRetry, RetryableHandlerFailure, RetryExhausted } from '../src/retry.mts';
const event = { id: 'bounded-1', type: 'synthetic.updated', payload: { count: 2 } };
function sqlite(t) {
  const root = mkdtempSync(join(tmpdir(), 'retry-ledger-')), path = join(root, 'receipts.db');
  t.after(() => rmSync(root, { recursive: true, force: true }));
  const ledger = new SqliteReplay(path); t.after(() => ledger.close());
  return { ledger, path };
}
for (const mode of ['memory', 'sqlite']) test(`${mode}: retries only failed work within the budget and suppresses duplicates`, async t => {
  const ledger = mode === 'memory' ? new MemoryReplay() : sqlite(t).ledger;
  let audit = 0, notify = 0;
  const hs = [{ id: 'audit', run() { audit++; } }, { id: 'notify', run() { if (++notify < 3) throw new RetryableHandlerFailure('transient'); } }];
  const result = await deliverWithRetry(ledger, event, hs, { delaysMs: [0, 1] });
  assert.deepEqual(result, { attempts: 3, delaysMs: [0, 1], result: { executed: ['notify'], skipped: ['audit'] } });
  assert.equal(Object.isFrozen(result), true); assert.equal(Object.isFrozen(result.delaysMs), true);
  assert.deepEqual(await deliverWithRetry(ledger, event, hs), { attempts: 1, delaysMs: [], result: { executed: [], skipped: ['audit', 'notify'] } });
  assert.deepEqual([audit, notify], [1, 3]);
});
test('exhaustion retains final aggregate cause and attempt count', async () => {
  let calls = 0; const reason = new RetryableHandlerFailure('still unavailable');
  await assert.rejects(deliverWithRetry(new MemoryReplay(), event, [{ id: 'a', run() { calls++; throw reason; } }], { maxAttempts: 2, delaysMs: [0] }), e => {
    assert.equal(e instanceof RetryExhausted, true); assert.equal(e.attempts, 2);
    assert.equal(e.cause instanceof DispatchFailure, true); assert.equal(e.cause.failures[0].reason, reason); return true;
  }); assert.equal(calls, 2);
});
test('primitive, unknown and mixed permanent failures are not retried', async () => {
  for (const reason of [null, new Error('timeout'), '503']) {
    let calls = 0;
    await assert.rejects(deliverWithRetry(new MemoryReplay(), event, [{ id: 'a', run() { calls++; throw reason; } }]), DispatchFailure);
    assert.equal(calls, 1);
  }
  let calls = 0;
  await assert.rejects(deliverWithRetry(new MemoryReplay(), event, [{ id: 'a', run() { calls++; throw new RetryableHandlerFailure(); } }, { id: 'b', run() { calls++; throw new Error(); } }]), DispatchFailure);
  assert.equal(calls, 2);
});
test('busy, conflict, capacity and internal errors pass through unchanged', async () => {
  for (const error of [new ReplayBusy(), new ReplayConflict(), new ReplayCapacity(), new Error('storage')]) {
    let attempts = 0, callbacks = 0;
    const ledger = { async deliver() { attempts++; throw error; } };
    await assert.rejects(deliverWithRetry(ledger, event, [{ id: 'a', run() { callbacks++; } }]), e => e === error);
    assert.deepEqual([attempts, callbacks], [1, 0]);
  }
});
test('SQLite receipt-write failure cannot automatically replay an effect', async t => {
  const { ledger, path } = sqlite(t), db = new DatabaseSync(path); t.after(() => db.close());
  db.exec("CREATE TRIGGER reject_receipt BEFORE UPDATE OF completed ON replay_events BEGIN SELECT RAISE(ABORT,'synthetic disk failure'); END;");
  let effects = 0;
  await assert.rejects(deliverWithRetry(ledger, event, [{ id: 'effect', run() { effects++; } }], { delaysMs: [0, 0] }), DispatchFailure);
  assert.equal(effects, 1); assert.equal(db.prepare('SELECT completed FROM replay_events').get().completed, '[]');
});
test('abort before delivery prevents callbacks', async () => {
  let calls = 0;
  await assert.rejects(deliverWithRetry(new MemoryReplay(), event, [{ id: 'a', run() { calls++; } }], { signal: AbortSignal.abort(new Error('stop')) }), /stop/);
  assert.equal(calls, 0);
});
test('abort during a real backoff prevents another ledger attempt', async () => {
  let calls = 0; const controller = new AbortController();
  const ledger = { async deliver() {
    calls++; setTimeout(() => controller.abort(), 5);
    throw new DispatchFailure(event, [{ handlerId: 'a', reason: new RetryableHandlerFailure(), error: new Error() }]);
  } };
  await assert.rejects(deliverWithRetry(ledger, event, [], { signal: controller.signal, delaysMs: [1000, 1000] }), { name: 'AbortError' });
  assert.equal(calls, 1);
});
test('aborted in-flight failure settles receipts before future attempts stop', async () => {
  const controller = new AbortController(); let enter, release, audit = 0, notify = 0;
  const entered = new Promise(r => enter = r), pending = new Promise(r => release = r), ledger = new MemoryReplay();
  const hs = [{ id: 'audit', run() { audit++; } }, { id: 'notify', async run() { notify++; enter(); await pending; throw new RetryableHandlerFailure(); } }];
  const retry = deliverWithRetry(ledger, event, hs, { signal: controller.signal });
  await entered; controller.abort(); release();
  await assert.rejects(retry, { name: 'AbortError' }); assert.deepEqual([audit, notify], [1, 1]);
  assert.deepEqual(await ledger.deliver(event, [{ id: 'audit', run() { audit++; } }, { id: 'notify', run() { notify++; } }]), { executed: ['notify'], skipped: ['audit'] });
  assert.deepEqual([audit, notify], [1, 2]);
});
test('event, handler plan and delay configuration are snapshotted across retries', async () => {
  const mutable = { ...event, payload: { count: 2 } }, delaysMs = [0], seen = []; let calls = 0;
  const hs = [{ id: 'a', run(e) {
    seen.push(e.payload.count); mutable.payload.count = 9; hs[0] = { id: 'changed', run() { throw new Error(); } }; delaysMs[0] = -1;
    if (++calls === 1) throw new RetryableHandlerFailure();
  } }];
  assert.equal((await deliverWithRetry(new MemoryReplay(), mutable, hs, { maxAttempts: 2, delaysMs })).attempts, 2);
  assert.deepEqual(seen, [2, 2]);
});
test('invalid input/configuration fails before invoking a ledger', async () => {
  let calls = 0; const ledger = { async deliver() { calls++; return { executed: [], skipped: [] }; } };
  for (const options of [{ maxAttempts: null }, { delaysMs: null }, { maxAttempts: 0 }, { maxAttempts: 11 }, { maxAttempts: 1.5 }, { maxAttempts: 2, delaysMs: [] }, { delaysMs: [1, NaN] }, { delaysMs: [0, 60001] }, { delaysMs: Array(2) }, { signal: {} }, { maxAttempts: 10, delaysMs: Array(9).fill(60000) }]) await assert.rejects(deliverWithRetry(ledger, event, [], options), TypeError);
  await assert.rejects(deliverWithRetry(ledger, { ...event, payload: NaN }, []), TypeError);
  assert.equal(calls, 0);
});
test('SQLite reserved events remain blocked without takeover or callbacks', async t => {
  const { ledger, path } = sqlite(t), db = new DatabaseSync(path); t.after(() => db.close());
  const hs = [{ id: 'a', run() {} }]; await ledger.deliver(event, hs);
  db.exec("UPDATE replay_events SET active=1, owner='synthetic-interruption'");
  let calls = 0;
  await assert.rejects(deliverWithRetry(ledger, event, [{ id: 'a', run() { calls++; } }]), ReplayBusy);
  assert.equal(calls, 0); assert.equal(db.prepare('SELECT active FROM replay_events').get().active, 1);
});
test('successful in-flight settlement is returned even if signal was aborted', async () => {
  const controller = new AbortController();
  const result = await deliverWithRetry(new MemoryReplay(), event, [{ id: 'a', run() { controller.abort(); } }], { signal: controller.signal });
  assert.equal(result.attempts, 1); assert.deepEqual(result.result, { executed: ['a'], skipped: [] });
});
test('real retry walkthrough is portable and matches the committed JSON', async () => {
  const { spawnSync } = await import('node:child_process');
  const { fileURLToPath } = await import('node:url');
  const { readFileSync } = await import('node:fs');
  const result = spawnSync(process.execPath, [fileURLToPath(new URL('../demo-retry.mjs', import.meta.url))], { cwd: tmpdir(), encoding: 'utf8', timeout: 15000 });
  assert.equal(result.status, 0, result.stderr);
  assert.deepEqual(JSON.parse(result.stdout), JSON.parse(readFileSync(new URL('../demo-retry-output.json', import.meta.url), 'utf8')));
});

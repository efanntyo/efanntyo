import assert from 'node:assert/strict';
import { test } from 'node:test';
import { MemoryReplay, ReplayConflict, ReplayBusy, ReplayCapacity } from '../src/replay.mts';
import { DispatchFailure } from '../src/dispatch.mts';
const event = () => ({ id: 'synthetic-1', type: 'work.closed', payload: { b: 2, a: [1, null] } });
const handler = (id, run = () => {}) => ({ id, run });
function gate() { let resolve; const promise = new Promise(r => { resolve = r; }); return { promise, resolve }; }

test('successful handlers are skipped when failed work is explicitly replayed', async () => {
  const ledger = new MemoryReplay(); let audit = 0, notify = 0;
  const handlers = [handler('audit', () => { audit++; }), handler('notify', () => { if (++notify === 1) throw null; })];
  await assert.rejects(ledger.deliver(event(), handlers), e => e instanceof DispatchFailure && e.errors[0].cause === null);
  assert.deepEqual(await ledger.deliver(event(), handlers), { executed: ['notify'], skipped: ['audit'] });
  assert.deepEqual([audit, notify], [1, 2]);
  assert.deepEqual(await ledger.deliver(event(), handlers), { executed: [], skipped: ['audit', 'notify'] });
  assert.deepEqual([audit, notify], [1, 2]);
});
test('equivalent object key order shares a receipt, array order does not', async () => {
  const ledger = new MemoryReplay(); let count = 0; const hs = [handler('h', () => { count++; })];
  await ledger.deliver(event(), hs);
  const reordered = { ...event(), payload: { a: [1, null], b: 2 } };
  assert.deepEqual(await ledger.deliver(reordered, hs), { executed: [], skipped: ['h'] });
  await assert.rejects(ledger.deliver({ ...reordered, payload: { a: [null, 1], b: 2 } }, hs), ReplayConflict);
  assert.equal(count, 1);
});
test('changed type, payload, ordered IDs or added/removed handler conflicts before callbacks', async () => {
  const ledger = new MemoryReplay(); const original = [handler('one'), handler('two')];
  await ledger.deliver(event(), original); let called = 0; const h = id => handler(id, () => { called++; });
  for (const [e, hs] of [[{ ...event(), type: 'other' }, original], [{ ...event(), payload: null }, original],
      [event(), [h('two'), h('one')]], [event(), [h('one')]], [event(), [...original, h('three')]]]) {
    await assert.rejects(ledger.deliver(e, hs), ReplayConflict);
  }
  assert.equal(called, 0);
});
test('concurrent same-event attempts reject Busy; reservation releases after failure', async () => {
  const ledger = new MemoryReplay(); const started = gate(), release = gate(); let count = 0;
  const hs = [handler('h', async () => { if (++count === 1) { started.resolve(); await release.promise; throw 'first'; } })];
  const first = ledger.deliver(event(), hs); const failure = assert.rejects(first, DispatchFailure);
  await started.promise;
  await assert.rejects(ledger.deliver(event(), hs), ReplayBusy); assert.equal(count, 1);
  release.resolve(); await failure;
  assert.deepEqual(await ledger.deliver(event(), hs), { executed: ['h'], skipped: [] });
  assert.equal(count, 2);
});
test('different event IDs may progress while another event is blocked', async () => {
  const ledger = new MemoryReplay(); const started = gate(), release = gate();
  const blocked = ledger.deliver(event(), [handler('h', async () => { started.resolve(); await release.promise; })]);
  await started.promise;
  assert.deepEqual(await ledger.deliver({ ...event(), id: 'other' }, [handler('h')]), { executed: ['h'], skipped: [] });
  release.resolve(); await blocked;
});
test('later success is retained even when an earlier handler throws synchronously', async () => {
  const ledger = new MemoryReplay(); let last = 0;
  const error = Object.freeze(new Error('frozen'));
  const hs = [handler('failure', () => { throw error; }), handler('last', async () => { await Promise.resolve(); last++; })];
  for (let i = 0; i < 2; i++) await assert.rejects(ledger.deliver(event(), hs), e => e instanceof DispatchFailure && e.errors[0] === error);
  assert.equal(last, 1);
});
test('payload and registration snapshots survive caller mutation and freeze callback JSON', async () => {
  const ledger = new MemoryReplay(); const e = event(); let received;
  const hs = [handler('h', delivered => { received = delivered; assert.equal(Object.isFrozen(delivered.payload.a), true); })];
  const pending = ledger.deliver(e, hs); e.payload.a[0] = 99; hs[0].id = 'changed'; hs.length = 0;
  await pending;
  assert.deepEqual([...received.payload.a], [1, null]);
  assert.deepEqual(await ledger.deliver(event(), [handler('h')]), { executed: [], skipped: ['h'] });
});
test('unsupported JSON data/accessors fail without executing callbacks or consuming capacity', async () => {
  const ledger = new MemoryReplay(1); let calls = 0;
  const cycle = {}; cycle.self = cycle;
  const accessor = { get x() { assert.fail('getter executed'); } };
  for (const payload of [undefined, NaN, Infinity, 1n, Symbol('x'), () => {}, new Date(), cycle, accessor,
      [undefined], Array(1), Object.defineProperty({}, 'x', { value: 1 }), { [Symbol('key')]: 1 }]) {
    await assert.rejects(ledger.deliver({ ...event(), payload }, [handler('h', () => { calls++; })]), TypeError);
  }
  assert.equal(calls, 0);
  await ledger.deliver(event(), [handler('h')]);
});
test('capacity never silently evicts receipts; recorded events still replay', async () => {
  const ledger = new MemoryReplay(1); let calls = 0; const hs = [handler('h', () => { calls++; })];
  await ledger.deliver(event(), hs);
  await assert.rejects(ledger.deliver({ ...event(), id: 'two' }, hs), ReplayCapacity);
  assert.deepEqual(await ledger.deliver(event(), hs), { executed: [], skipped: ['h'] });
  assert.equal(calls, 1);
});
test('constructor and registration validation reject before any callback', async () => {
  for (const n of [0, -1, 1.5, Infinity, '2']) assert.throws(() => new MemoryReplay(n), TypeError);
  const ledger = new MemoryReplay(1);
  for (const hs of [Array(1), [handler('same'), handler('same')], [null]]) await assert.rejects(ledger.deliver(event(), hs), TypeError);
  await ledger.deliver(event(), [handler('valid')]);
});
test('new ledger or new event ID does not inherit success receipts', async () => {
  let count = 0; const hs = [handler('h', () => { count++; })]; const ledger = new MemoryReplay();
  await ledger.deliver(event(), hs); await new MemoryReplay().deliver(event(), hs);
  await ledger.deliver({ ...event(), id: 'two' }, hs); assert.equal(count, 3);
});
test('side effect followed by rejection may repeat: ledger cannot provide exactly-once work', async () => {
  const ledger = new MemoryReplay(); let effects = 0;
  const hs = [handler('h', () => { effects++; throw new Error('after side effect'); })];
  await assert.rejects(ledger.deliver(event(), hs), DispatchFailure);
  await assert.rejects(ledger.deliver(event(), hs), DispatchFailure);
  assert.equal(effects, 2);
});
test('JSON keys such as __proto__ and shared subobjects remain safe and deterministic', async () => {
  const ledger = new MemoryReplay(); const shared = { safe: true }; let delivered;
  const payload = JSON.parse('{"__proto__":{"safe":true},"constructor":1}'); payload.x = shared; payload.y = shared;
  await ledger.deliver({ ...event(), payload }, [handler('h', e => { delivered = e.payload; })]);
  assert.equal(Object.getPrototypeOf(delivered), null);
  assert.equal(Object.hasOwn(delivered, '__proto__'), true);
  assert.equal(Object.getPrototypeOf({}), Object.prototype);
  assert.deepEqual(await ledger.deliver({ ...event(), payload }, [handler('h')]), { executed: [], skipped: ['h'] });
});

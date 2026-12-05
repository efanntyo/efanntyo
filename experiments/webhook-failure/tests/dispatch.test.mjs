import assert from 'node:assert/strict';
import { test } from 'node:test';
import { dispatch, DispatchFailure } from '../src/dispatch.mts';

const event = Object.freeze({ id: 'event-001', type: 'synthetic.work-order', payload: { asset: 'SIM-01' } });
const fail = (id, reason) => ({ id, run() { throw reason; } });
function gate() { let release; const promise = new Promise(resolve => { release = resolve; }); return { promise, release }; }

async function rejection(promise) {
  try { await promise; } catch (e) { assert.ok(e instanceof DispatchFailure); return e; }
  assert.fail('expected DispatchFailure');
}

test('success, empty handlers and async thenable fulfillment resolve', async () => {
  await dispatch(event, []);
  await dispatch(event, [{ id: 'sync', run: () => 42 }, { id: 'thenable', run: () => ({ then(resolve) { resolve('ok'); } }) }]);
});
test('all primitive reasons retain exact cause and handler context', async () => {
  const reasons = [null, undefined, 0, false, '', 7n, Symbol('test')];
  const e = await rejection(dispatch(event, reasons.map((reason, i) => fail(`h${i}`, reason))));
  assert.deepEqual(e.event, { id: event.id, type: event.type });
  assert.equal(e.failures.length, reasons.length);
  reasons.forEach((reason, i) => {
    assert.equal(e.failures[i].handlerId, `h${i}`);
    assert.ok(Object.is(e.failures[i].reason, reason));
    assert.ok(Object.is(e.errors[i].cause, reason));
    assert.ok(e.errors[i] instanceof Error);
  });
});
test('frozen Error rejection keeps identity and is never annotated', async () => {
  const original = Object.freeze(new Error('known'));
  const e = await rejection(dispatch(event, [fail('frozen', original)]));
  assert.equal(e.errors[0], original);
  assert.equal(e.failures[0].reason, original);
  assert.equal(Object.hasOwn(original, 'event'), false);
});
test('objects/functions are causes; coercion and message getters are not executed', async () => {
  const object = { toString() { assert.fail('coerced'); }, get message() { assert.fail('getter'); } };
  const fn = () => {};
  const e = await rejection(dispatch(event, [fail('object', object), fail('function', fn)]));
  assert.equal(e.errors[0].cause, object);
  assert.equal(e.errors[1].cause, fn);
});
test('synchronous throws do not prevent sibling invocation or completion', async () => {
  let completed = false;
  const e = await rejection(dispatch(event, [fail('first', null), { id: 'second', async run() { await Promise.resolve(); completed = true; } }]));
  assert.equal(completed, true);
  assert.deepEqual(e.failures.map(f => f.handlerId), ['first']);
});
test('no early report before slow sibling settles; errors follow registration order', async () => {
  const slow = gate(); const started = gate(); let settled = false;
  const result = dispatch(event, [
    { id: 'slow', async run() { started.release(); await slow.promise; throw 'later'; } }, fail('fast', 'earlier')
  ]).then(() => { settled = true; }, e => { settled = true; return e; });
  await started.promise;
  await Promise.resolve();
  assert.equal(settled, false);
  slow.release();
  const e = await result;
  assert.ok(e instanceof DispatchFailure);
  assert.deepEqual(e.failures.map(f => f.handlerId), ['slow', 'fast']);
});
test('registration snapshot survives caller array and registration mutation', async () => {
  const started = gate(); const release = gate(); let count = 0;
  const handler = { id: 'original', async run() { count++; started.release(); await release.promise; throw 'x'; } };
  const handlers = [handler];
  const result = rejection(dispatch(event, handlers));
  handler.id = 'changed'; handler.run = () => assert.fail('replaced callback'); handlers.length = 0;
  await started.promise; release.release();
  const e = await result;
  assert.equal(count, 1); assert.equal(e.failures[0].handlerId, 'original');
});
test('event metadata snapshot survives caller changes; callback envelope is frozen', async () => {
  const input = { ...event };
  const result = rejection(dispatch(input, [{ id: 'h', run(delivered) { assert.equal(delivered.id, 'event-001'); assert.equal(Object.isFrozen(delivered), true); throw 0; } }]));
  input.id = 'changed'; input.type = 'changed';
  const e = await result; assert.equal(e.event.id, 'event-001');
});
test('invalid event/registration is rejected before any callback executes', async () => {
  let calls = 0; const ok = { id: 'ok', run() { calls++; } };
  for (const value of [null, {}, { ...event, id: '' }, { ...event, type: ' padded ' }]) {
    await assert.rejects(dispatch(value, [ok]), TypeError);
  }
  for (const handlers of [Array(1), null, [ok, { id: 'bad', run: null }], [ok, { ...ok }], [ok, null]]) {
    await assert.rejects(dispatch(event, handlers), TypeError);
  }
  assert.equal(calls, 0);
});
test('same event can be dispatched twice: deduplication is not implemented', async () => {
  let calls = 0; const handlers = [{ id: 'h', run() { calls++; } }];
  await dispatch(event, handlers); await dispatch(event, handlers); assert.equal(calls, 2);
});
test('async rejection and rejected thenable join one aggregate', async () => {
  const e = await rejection(dispatch(event, [{ id: 'async', run: () => Promise.reject(null) }, { id: 'thenable', run: () => ({ then(_, reject) { reject(false); } }) }]));
  assert.deepEqual(e.failures.map(f => f.reason), [null, false]);
});
test('failure descriptor arrays are frozen without freezing original causes', async () => {
  const reason = { useful: true }; const e = await rejection(dispatch(event, [fail('h', reason)]));
  assert.equal(Object.isFrozen(e.failures), true); assert.equal(Object.isFrozen(e.failures[0]), true);
  assert.equal(Object.isFrozen(reason), false); assert.equal(Object.isFrozen(e.event), true);
});

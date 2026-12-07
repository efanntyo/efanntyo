import assert from 'node:assert/strict';
import { test } from 'node:test';
import { mkdtempSync, rmSync, readFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { spawnSync } from 'node:child_process';
import { fileURLToPath } from 'node:url';
import { DatabaseSync } from 'node:sqlite';
import { SqliteReplay } from '../src/sqlite-replay.mts';
import { ReplayBusy, ReplayCapacity, ReplayConflict } from '../src/replay.mts';
import { DispatchFailure } from '../src/dispatch.mts';
const url = new URL('../src/sqlite-replay.mts', import.meta.url).href;
const event = { id: 'one', type: 'work', payload: { a: 1, b: null } };
function workspace(t) {
  const directory = mkdtempSync(join(tmpdir(), 'replay-test-'));
  t.after(() => rmSync(directory, { recursive: true, force: true }));
  return join(directory, 'receipts.sqlite');
}
function child(path, body) {
  return spawnSync(process.execPath, ['--input-type=module', '-e',
    `import { SqliteReplay } from ${JSON.stringify(url)};
     const ledger = new SqliteReplay(${JSON.stringify(path)});
     const event = ${JSON.stringify(event)};
     ${body}`], { encoding: 'utf8', timeout: 10000 });
}

test('three-process restart demo validates persisted successes and cleans temporary effects', () => {
  const result = spawnSync(process.execPath, [fileURLToPath(new URL('../demo-sqlite.mjs', import.meta.url))],
    { cwd: tmpdir(), encoding: 'utf8', timeout: 20000 });
  assert.equal(result.status, 0, result.stderr);
  assert.match(result.stdout, /three fresh processes preserve completed-handler receipts/);
  assert.match(result.stdout, /"audit":1,"notify":2/);
});
test('same event is reserved across database connections and processes; active close is refused', async t => {
  const path = workspace(t), first = new SqliteReplay(path), second = new SqliteReplay(path);
  let release, entered;
  const gate = new Promise(r => { release = r; }), started = new Promise(r => { entered = r; });
  const handlers = [{ id: 'h', async run() { entered(); await gate; } }];
  const running = first.deliver(event, handlers); await started;
  assert.throws(() => first.close(), ReplayBusy);
  await assert.rejects(second.deliver(event, handlers), ReplayBusy);
  const competing = child(path, `try { await ledger.deliver(event, [{id:'h',run(){throw new Error('must not run')}}]); process.exitCode=9; }
    catch (e) { if (e.constructor.name !== 'ReplayBusy') throw e; console.log('Busy'); } finally { ledger.close(); }`);
  assert.equal(competing.status, 0, competing.stderr); assert.match(competing.stdout, /Busy/);
  release(); await running;
  assert.deepEqual(await second.deliver(event, handlers), { executed: [], skipped: ['h'] });
  first.close(); second.close();
});
test('interrupted process stays blocked on restart rather than guessing side-effect safety', async t => {
  const path = workspace(t);
  const stopped = child(path, `await ledger.deliver(event,[{id:'h',run(){process.exit(17)}}]);`);
  assert.equal(stopped.status, 17, stopped.stderr);
  const ledger = new SqliteReplay(path);
  let calls = 0;
  await assert.rejects(ledger.deliver(event, [{ id: 'h', run() { calls++; } }]), ReplayBusy);
  assert.equal(calls, 0); ledger.close();
});
test('persisted identity binds type, canonical payload and ordered plan before callbacks', async t => {
  const path = workspace(t); let ledger = new SqliteReplay(path);
  const handlers = [{ id: 'a', run() {} }, { id: 'b', run() {} }];
  await ledger.deliver(event, handlers); ledger.close(); ledger = new SqliteReplay(path);
  assert.deepEqual(await ledger.deliver({ ...event, payload: { b: null, a: 1 } }, handlers), { executed: [], skipped: ['a', 'b'] });
  let calls = 0; const h = id => ({ id, run() { calls++; } });
  for (const [e, hs] of [[{ ...event, type: 'other' }, handlers], [{ ...event, payload: null }, handlers],
    [event, [h('b'), h('a')]], [event, [h('a')]]]) await assert.rejects(ledger.deliver(e, hs), ReplayConflict);
  assert.equal(calls, 0); ledger.close();
});
test('capacity retains old receipts and invalid JSON never consumes a slot', async t => {
  const path = workspace(t); let ledger = new SqliteReplay(path, 1);
  const handlers = [{ id: 'h', run() {} }];
  await assert.rejects(ledger.deliver({ ...event, payload: NaN }, handlers), TypeError);
  await ledger.deliver(event, handlers); ledger.close(); ledger = new SqliteReplay(path, 1);
  await assert.rejects(ledger.deliver({ ...event, id: 'two' }, handlers), ReplayCapacity);
  assert.deepEqual(await ledger.deliver(event, handlers), { executed: [], skipped: ['h'] }); ledger.close();
});
test('fulfilled sibling receipts survive failure; failed side effects may repeat after reopen', async t => {
  const path = workspace(t); let ledger = new SqliteReplay(path), audit = 0, effects = 0;
  const handlers = [{ id: 'audit', run() { audit++; } }, { id: 'effect', run() { effects++; throw null; } }];
  await assert.rejects(ledger.deliver(event, handlers), e => e instanceof DispatchFailure && e.failures[0].reason === null);
  ledger.close(); ledger = new SqliteReplay(path);
  await assert.rejects(ledger.deliver(event, handlers), DispatchFailure);
  assert.deepEqual([audit, effects], [1, 2]); ledger.close();
});
test('unknown database/version is refused without changing its contents', t => {
  for (const version of [0, 2]) {
    const path = workspace(t), db = new DatabaseSync(path);
    db.exec(`CREATE TABLE unrelated(x TEXT); INSERT INTO unrelated VALUES ('keep'); PRAGMA user_version=${version}`);
    db.close(); const before = readFileSync(path);
    assert.throws(() => new SqliteReplay(path), /unrecognized/);
    assert.deepEqual(readFileSync(path), before);
  }
});
test('invalid constructor options fail before creating a database', t => {
  const path = workspace(t);
  for (const n of [0, -1, 1.5, Infinity, '2']) assert.throws(() => new SqliteReplay(path, n), TypeError);
  for (const path of ['', ':memory:']) assert.throws(() => new SqliteReplay(path), TypeError);
});
test('receipt write failure cannot produce success or a false completed receipt', async t => {
  const path = workspace(t), ledger = new SqliteReplay(path), db = new DatabaseSync(path);
  db.exec("CREATE TRIGGER reject_receipt BEFORE UPDATE OF completed ON replay_events BEGIN SELECT RAISE(ABORT,'synthetic disk failure'); END;");
  let effects = 0; const hs = [{ id: 'h', run() { effects++; } }];
  await assert.rejects(ledger.deliver(event, hs), DispatchFailure);
  assert.equal(db.prepare('SELECT active, completed FROM replay_events').get().active, 0);
  assert.equal(db.prepare('SELECT completed FROM replay_events').get().completed, '[]');
  db.exec('DROP TRIGGER reject_receipt');
  assert.deepEqual(await ledger.deliver(event, hs), { executed: ['h'], skipped: [] });
  assert.equal(effects, 2); db.close(); ledger.close();
});
test('malformed persisted completion data fails before callbacks and rolls back claim', async t => {
  const path = workspace(t), ledger = new SqliteReplay(path), db = new DatabaseSync(path);
  await ledger.deliver(event, [{ id: 'h', run() {} }]);
  db.prepare('UPDATE replay_events SET completed = ?').run('["unknown-handler"]');
  let calls = 0;
  await assert.rejects(ledger.deliver(event, [{ id: 'h', run() { calls++; } }]), /invalid stored receipts/);
  assert.equal(calls, 0); assert.equal(db.prepare('SELECT active FROM replay_events').get().active, 0);
  db.close(); ledger.close();
});

import test from 'node:test';
import assert from 'node:assert/strict';
import { DatabaseSync } from 'node:sqlite';
import { mkdtempSync, readFileSync, rmSync, existsSync, cpSync, writeFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { spawnSync } from 'node:child_process';
import { fileURLToPath } from 'node:url';
import { SqliteReplay } from '../src/sqlite-replay.mts';
import { ReplayBusy } from '../src/replay.mts';
import { planReconciliation } from '../src/reconcile-plan.mts';
const event = { id: 'fixture-event', type: 'work.closed', payload: { label: 'SYNTHETIC-PRIVATE' } };
const observation = (handlerId, decision = 'confirmed_completed') => ({ handlerId, decision, evidence: 'isolated synthetic observation' });
const request = (observations = [observation('notify:v1')]) => ({ actor: 'reviewer', note: 'synthetic fixture', observations });
function workspace(t) { const root = mkdtempSync(join(tmpdir(), 'plan-test-')); t.after(() => rmSync(root, { recursive: true, force: true })); return root; }
async function fixture(t, extra = false) {
  const path = join(workspace(t), 'receipts.db'), ledger = new SqliteReplay(path);
  const hs = [{ id: 'audit:v1', run() {} }, { id: 'notify:v1', run() { throw null; } }];
  if (extra) hs.push({ id: 'ship:v1', run() { throw null; } });
  await assert.rejects(ledger.deliver(event, hs)); ledger.close();
  const db = new DatabaseSync(path); db.exec("UPDATE replay_events SET active=1, owner='fixture-owner'"); db.close();
  return path;
}
test('plan preserves receipts, binds exact state and omits database payload/owner', async t => {
  const path = await fixture(t), before = readFileSync(path), input = request();
  const plan = planReconciliation(path, event.id, input);
  assert.equal(plan.status, 'planned'); assert.equal(plan.mode, 'plan_only'); assert.equal(plan.requiresQuiescence, true);
  assert.deepEqual(plan.originalCompleted, ['audit:v1']); assert.deepEqual(plan.proposedCompleted, ['audit:v1', 'notify:v1']);
  assert.deepEqual(plan.replayable, []); assert.deepEqual(plan.unresolved, []);
  assert.equal(plan.expectedStateSha256, '7eca87bfa84494e19148589fc7262b5b5d58034947a68c172acb591b5de9f147');
  for (const secret of ['SYNTHETIC-PRIVATE', 'fixture-owner', 'work.closed']) assert.equal(JSON.stringify(plan).includes(secret), false);
  input.actor = 'changed'; input.observations[0].decision = 'unknown';
  assert.equal(plan.actor, 'reviewer'); assert.equal(plan.observations[0].decision, 'confirmed_completed');
  for (const value of [plan, plan.proposedCompleted, plan.originalCompleted, plan.replayable, plan.observations, plan.observations[0]]) assert.equal(Object.isFrozen(value), true);
  assert.deepEqual(readFileSync(path), before);
});
test('unknown decisions block; confirmed-not-completed is distinct and ordered by handler plan', async t => {
  const path = await fixture(t, true);
  const plan = planReconciliation(path, event.id, request([observation('ship:v1', 'unknown'), observation('notify:v1', 'confirmed_not_completed')]));
  assert.equal(plan.status, 'blocked_unknown'); assert.deepEqual(plan.unresolved, ['ship:v1']);
  assert.deepEqual(plan.replayable, ['notify:v1']); assert.deepEqual(plan.proposedCompleted, ['audit:v1']);
  assert.deepEqual(plan.observations.map(o => o.handlerId), ['notify:v1', 'ship:v1']);
});
test('missing, duplicate, completed, foreign and invalid observations are refused without writes', async t => {
  const path = await fixture(t), before = readFileSync(path);
  for (const observations of [[], [observation('notify:v1'), observation('notify:v1')], [observation('audit:v1')], [observation('other')], [{ ...observation('notify:v1'), decision: 'guess' }], [{ ...observation('notify:v1'), evidence: '' }], Array(1)]) {
    assert.throws(() => planReconciliation(path, event.id, request(observations)));
    assert.deepEqual(readFileSync(path), before);
  }
});
test('settled/missing events, unsupported schema and malformed identity are refused', async t => {
  const path = await fixture(t), db = new DatabaseSync(path); t.after(() => db.close());
  assert.throws(() => planReconciliation(path, 'absent', request()), /not found/);
  for (const sql of ["UPDATE replay_events SET active=0,owner=NULL", "UPDATE replay_events SET active=1,owner='fixture-owner'; PRAGMA user_version=2", "PRAGMA user_version=1; UPDATE replay_events SET signature='invalid-secret'"]) {
    db.exec(sql); const before = readFileSync(path);
    assert.throws(() => planReconciliation(path, event.id, request())); assert.deepEqual(readFileSync(path), before);
  }
});
test('state fingerprint changes when reservation ownership changes', async t => {
  const path = await fixture(t), first = planReconciliation(path, event.id, request());
  const db = new DatabaseSync(path); db.exec("UPDATE replay_events SET owner='different-owner'"); db.close();
  const second = planReconciliation(path, event.id, request());
  assert.notEqual(first.expectedStateSha256, second.expectedStateSha256);
  assert.deepEqual(first.proposedCompleted, second.proposedCompleted);
});
test('a live reserved worker can be inspected but is never declared stopped or released', async t => {
  const path = join(workspace(t), 'live.db'), ledger = new SqliteReplay(path); let enter, release;
  const entered = new Promise(r => enter = r), pending = new Promise(r => release = r);
  const hs = [{ id: 'audit:v1', run() {} }, { id: 'notify:v1', async run() { await new Promise(r => setImmediate(r)); enter(); await pending; } }];
  const delivery = ledger.deliver(event, hs); await entered;
  try {
    const before = readFileSync(path), plan = planReconciliation(path, event.id, request([observation('notify:v1', 'unknown')]));
    assert.equal(plan.requiresQuiescence, true); assert.equal(plan.status, 'blocked_unknown');
    await assert.rejects(ledger.deliver(event, hs), ReplayBusy); assert.deepEqual(readFileSync(path), before);
  } finally { release(); await delivery; ledger.close(); }
  assert.throws(() => planReconciliation(path, event.id, request([])), /only reserved/);
});
test('missing files and invalid configuration never initialize a database', t => {
  const path = join(workspace(t), 'missing.db');
  for (const [p, id, req] of [[path, event.id, request()], [path, ' ', request()], [':memory:', event.id, request()], [path, event.id, { ...request(), actor: '' }]]) assert.throws(() => planReconciliation(p, id, req));
  assert.equal(existsSync(path), false);
});
test('real interrupted-process demo is portable and changed expected evidence fails without success output', t => {
  const demo = fileURLToPath(new URL('../demo-reconcile-plan.mjs', import.meta.url));
  const result = spawnSync(process.execPath, [demo], { cwd: tmpdir(), encoding: 'utf8', timeout: 15000 });
  assert.equal(result.status, 0, result.stderr);
  const expected = JSON.parse(readFileSync(new URL('../demo-reconcile-plan-output.json', import.meta.url), 'utf8'));
  assert.deepEqual(JSON.parse(result.stdout), expected);
  const root = workspace(t), lab = fileURLToPath(new URL('..', import.meta.url));
  for (const name of ['src', 'demo-reconcile-plan.mjs', 'demo-reconcile-plan-output.json', 'interruption-stage.mjs']) cpSync(join(lab, name), join(root, name), { recursive: true });
  writeFileSync(join(root, 'demo-reconcile-plan-output.json'), JSON.stringify({ ...expected, proposedCompleted: ['notify:v1', 'audit:v1'] }));
  const failed = spawnSync(process.execPath, [join(root, 'demo-reconcile-plan.mjs')], { cwd: tmpdir(), encoding: 'utf8', timeout: 15000 });
  assert.notEqual(failed.status, 0); assert.equal(failed.stdout, '');
});

import test from 'node:test';
import assert from 'node:assert/strict';
import { mkdtempSync, readFileSync, writeFileSync, rmSync, existsSync, readdirSync, statSync, symlinkSync, lstatSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { spawnSync, spawn, execFileSync } from 'node:child_process';
import { fileURLToPath } from 'node:url';
import { DatabaseSync } from 'node:sqlite';
import { SqliteReplay } from '../src/sqlite-replay.mts';
import { planReconciliation } from '../src/reconcile-plan.mts';
const cli = fileURLToPath(new URL('../plan-reconciliation.mjs', import.meta.url));
const event = { id: 'export-1', type: 'synthetic.updated', payload: { label: 'SYNTHETIC-PRIVATE' } };
async function fixture(t, decision = 'confirmed_completed') {
  const root = mkdtempSync(join(tmpdir(), 'plan-cli-')); t.after(() => rmSync(root, { recursive: true, force: true }));
  const db = join(root, 'source.sqlite'), evidence = join(root, 'evidence.json'), output = join(root, 'plan.json');
  const ledger = new SqliteReplay(db);
  await assert.rejects(ledger.deliver(event, [{ id: 'a', run() {} }, { id: 'b', run() { throw null; } }])); ledger.close();
  const connection = new DatabaseSync(db); connection.exec("UPDATE replay_events SET active=1,owner='synthetic-reserved'"); connection.close();
  const request = { actor: 'synthetic-reviewer', note: 'local fixture evidence', observations: [{ handlerId: 'b', decision, evidence: 'isolated synthetic counter checked' }] };
  writeFileSync(evidence, JSON.stringify(request));
  return { root, db, evidence, output, request, args: ['--database', db, '--event', event.id, '--request', evidence] };
}
function run(args) { return spawnSync(process.execPath, [cli, ...args], { cwd: tmpdir(), encoding: 'utf8', timeout: 15000 }); }
test('exports complete plan from another directory with unchanged database and owner-only POSIX mode', async t => {
  const f = await fixture(t), before = readFileSync(f.db), result = run([...f.args, '--output', f.output]);
  assert.equal(result.status, 0, result.stderr);
  assert.deepEqual(JSON.parse(result.stdout), { written: true, mode: 'plan_only', status: 'planned', requiresQuiescence: true });
  assert.deepEqual(JSON.parse(readFileSync(f.output, 'utf8')), planReconciliation(f.db, event.id, f.request));
  assert.deepEqual(readFileSync(f.db), before);
  if (process.platform !== 'win32') assert.equal(statSync(f.output).mode & 0o777, 0o600);
  assert.equal(readdirSync(f.root).some(p => p.startsWith('.reconciliation-plan-')), false);
});
test('stdout mode emits full evidence/fingerprint without creating an output artifact', async t => {
  const f = await fixture(t), files = readdirSync(f.root).sort(), before = readFileSync(f.db), result = run(f.args);
  assert.equal(result.status, 0, result.stderr);
  assert.deepEqual(JSON.parse(result.stdout), planReconciliation(f.db, event.id, f.request));
  assert.deepEqual(readdirSync(f.root).sort(), files); assert.deepEqual(readFileSync(f.db), before);
});
test('unknown evidence exports a blocked review artifact and exits2 in file/stdout modes', async t => {
  const f = await fixture(t, 'unknown');
  for (const args of [f.args, [...f.args, '--output', f.output]]) {
    const result = run(args); assert.equal(result.status, 2, result.stderr); assert.equal(JSON.parse(result.stdout).status, 'blocked_unknown');
  }
  const plan = JSON.parse(readFileSync(f.output, 'utf8'));
  assert.deepEqual(plan.unresolved, ['b']); assert.deepEqual(plan.proposedCompleted, ['a']);
});
test('existing output, source database and evidence aliases are never overwritten', async t => {
  const f = await fixture(t); writeFileSync(f.output, 'SYNTHETIC-KEEP');
  for (const target of [f.output, f.db, f.evidence]) {
    const before = readFileSync(target), result = run([...f.args, '--output', target]);
    assert.equal(result.status, 1); assert.equal(result.stdout, ''); assert.match(result.stderr, /already exists/);
    assert.deepEqual(readFileSync(target), before);
  }
  if (process.platform !== 'win32') {
    const target = join(f.root, 'absent-target'), alias = join(f.root, 'dangling-output');
    symlinkSync(target, alias);
    const result = run([...f.args, '--output', alias]);
    assert.equal(result.status, 1); assert.match(result.stderr, /already exists/);
    assert.equal(lstatSync(alias).isSymbolicLink(), true); assert.equal(existsSync(target), false);
  }
});
test('malformed, oversized, invalid-UTF8 and extra-key requests fail before publishing', async t => {
  const f = await fixture(t), before = readFileSync(f.db);
  const inputs = ['{', Buffer.from([0xff]), Buffer.alloc(1024 * 1024 + 1, 32), JSON.stringify({ ...f.request, quiesced: true }),
    JSON.stringify({ ...f.request, observations: [{ ...f.request.observations[0], override: true }] })];
  for (const bytes of inputs) {
    writeFileSync(f.evidence, bytes); const result = run([...f.args, '--output', f.output]);
    assert.equal(result.status, 1); assert.equal(result.stdout, ''); assert.equal(existsSync(f.output), false); assert.deepEqual(readFileSync(f.db), before);
  }
  for (const args of [[], [...f.args, '--event', 'duplicate'], [...f.args, '--unknown', 'x'], [...f.args, '--output']]) {
    const result = run(args); assert.equal(result.status, 1); assert.equal(result.stdout, '');
  }
  assert.equal(run(['--help']).status, 0);
});
test('invalid stored identity errors expose no source payload and create no file', async t => {
  const f = await fixture(t), db = new DatabaseSync(f.db); db.exec("UPDATE replay_events SET signature='SYNTHETIC-PRIVATE-invalid-json'"); db.close();
  const before = readFileSync(f.db), result = run([...f.args, '--output', f.output]);
  assert.equal(result.status, 1); assert.equal(result.stdout, ''); assert.equal(result.stderr.includes('SYNTHETIC-PRIVATE'), false);
  assert.equal(existsSync(f.output), false); assert.deepEqual(readFileSync(f.db), before);
});
test('two real exporters competing for one new output publish exactly one complete artifact', async t => {
  const f = await fixture(t), before = readFileSync(f.db);
  function child() { return new Promise((resolve, reject) => {
    const p = spawn(process.execPath, [cli, ...f.args, '--output', f.output], { cwd: tmpdir() });
    let stdout = '', stderr = ''; const timer = setTimeout(() => p.kill(), 15000);
    p.stdout.on('data', x => stdout += x); p.stderr.on('data', x => stderr += x);
    p.on('error', e => { clearTimeout(timer); reject(e); }); p.on('close', status => { clearTimeout(timer); resolve({ status, stdout, stderr }); });
  }); }
  const results = await Promise.all([child(), child()]); assert.deepEqual(results.map(r => r.status).sort(), [0, 1]);
  assert.match(results.find(r => r.status === 1).stderr, /already exists/);
  assert.deepEqual(JSON.parse(readFileSync(f.output, 'utf8')), planReconciliation(f.db, event.id, f.request));
  assert.deepEqual(readFileSync(f.db), before); assert.equal(readdirSync(f.root).some(p => p.startsWith('.reconciliation-plan-')), false);
});
test('complete CLI walkthrough runs from another directory and matches committed stdout', () => {
  const result = spawnSync(process.execPath, [fileURLToPath(new URL('../demo-reconcile-cli.mjs', import.meta.url))],
    { cwd: tmpdir(), encoding: 'utf8', timeout: 15000 });
  assert.equal(result.status, 0, result.stderr);
  assert.equal(result.stdout, readFileSync(new URL('../demo-reconcile-cli-output.json', import.meta.url), 'utf8'));
});

test('POSIX FIFO evidence without a writer is rejected without waiting or changing artifacts', { skip: process.platform === 'win32' }, async t => {
  const f = await fixture(t), before = readFileSync(f.db), fifo = join(f.root, 'request.fifo');
  execFileSync('mkfifo', [fifo]);
  const args = [...f.args]; args[args.indexOf('--request') + 1] = fifo;
  const result = spawnSync(process.execPath, [cli, ...args, '--output', f.output],
    { cwd: tmpdir(), encoding: 'utf8', timeout: 2000 });
  assert.equal(result.error, undefined, 'request opening must not wait for a FIFO writer');
  assert.equal(result.status, 1); assert.equal(result.signal, null); assert.equal(result.stdout, '');
  assert.match(result.stderr, /valid bounded UTF-8 evidence request/);
  assert.equal(existsSync(f.output), false); assert.equal(lstatSync(fifo).isFIFO(), true);
  assert.deepEqual(readFileSync(f.db), before);
  assert.equal(readdirSync(f.root).some(p => p.startsWith('.reconciliation-plan-')), false);
});

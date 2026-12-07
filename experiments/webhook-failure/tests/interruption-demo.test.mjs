import assert from 'node:assert/strict';
import { test } from 'node:test';
import { cpSync, mkdtempSync, readFileSync, rmSync, writeFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { fileURLToPath } from 'node:url';
import { spawnSync } from 'node:child_process';
const root = fileURLToPath(new URL('../', import.meta.url));
function fixture(t) {
  const directory = mkdtempSync(join(tmpdir(), 'interruption-walkthrough-'));
  t.after(() => rmSync(directory, { recursive: true, force: true }));
  for (const path of ['src', 'demo-interruption.mjs', 'interruption-stage.mjs', 'demo-interruption-output.json']) {
    cpSync(join(root, path), join(directory, path), { recursive: true });
  }
  return directory;
}
function verify(directory) {
  return spawnSync(process.execPath, [join(directory, 'demo-interruption.mjs')],
    { cwd: tmpdir(), encoding: 'utf8', timeout: 15000 });
}
test('real interruption exposes effect/receipt gap and zero replay callbacks from another directory', t => {
  const result = verify(fixture(t));
  assert.equal(result.status, 0, result.stderr);
  const json = result.stdout.slice(0, result.stdout.lastIndexOf('\nPASS:'));
  const report = JSON.parse(json);
  assert.deepEqual(report.receipt.completed, ['audit:v1']);
  assert.deepEqual(report.receipt.pending, ['notify:v1']);
  assert.deepEqual(report.syntheticEffects, { audit: 1, notify: 1 });
  assert.equal(report.replayCallbacks, 0); assert.equal(report.databaseUnchanged, true);
  assert.equal(result.stdout.includes('SYNTHETIC-PRIVATE'), false);
});
test('equal receipt counts cannot hide changed handler evidence in the expected output', t => {
  const directory = fixture(t), path = join(directory, 'demo-interruption-output.json');
  const report = JSON.parse(readFileSync(path, 'utf8'));
  report.receipt.completed = ['notify:v1']; report.receipt.pending = ['audit:v1'];
  writeFileSync(path, JSON.stringify(report));
  const result = verify(directory);
  assert.equal(result.status, 1); assert.equal(result.stdout, '');
  assert.match(result.stderr, /interruption evidence mismatch/);
});
test('normal child exit is refused even if stdout pretends to report expected evidence', t => {
  const directory = fixture(t), report = readFileSync(join(directory, 'demo-interruption-output.json'), 'utf8');
  writeFileSync(join(directory, 'interruption-stage.mjs'), `process.stdout.write(${JSON.stringify(report)});`);
  const result = verify(directory);
  assert.equal(result.status, 1); assert.equal(result.stdout, '');
  assert.match(result.stderr, /intentional exit missing/);
});
test('expected exit code alone cannot substitute for actual database/counter artifacts', t => {
  const directory = fixture(t);
  writeFileSync(join(directory, 'interruption-stage.mjs'), 'process.exit(23);');
  const result = verify(directory);
  assert.equal(result.status, 1); assert.equal(result.stdout, '');
});

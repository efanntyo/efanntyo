import assert from 'node:assert/strict';
import { test } from 'node:test';
import { cpSync, mkdtempSync, readFileSync, rmSync, writeFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { fileURLToPath } from 'node:url';
import { spawnSync } from 'node:child_process';

const root = fileURLToPath(new URL('../', import.meta.url));
function fixture(t) {
  const directory = mkdtempSync(join(tmpdir(), 'webhook-walkthrough-'));
  t.after(() => rmSync(directory, { recursive: true, force: true }));
  for (const path of ['src', 'demo.mjs', 'demo-replay.mjs', 'demo-output.json', 'demo-replay-output.json', 'demo-ledger.mjs', 'demo-ledger-output.json', 'verify-demo.mjs']) {
    cpSync(join(root, path), join(directory, path), { recursive: true });
  }
  return directory;
}
function verify(directory) {
  return spawnSync(process.execPath, [join(directory, 'verify-demo.mjs')], { cwd: tmpdir(), encoding: 'utf8', timeout: 15000 });
}
test('all three real walkthroughs verify from another working directory', t => {
  const result = verify(fixture(t));
  assert.equal(result.status, 0, result.stderr);
  assert.match(result.stdout, /^PASS: all three real demo subprocesses/);
});
test('a changed replay snapshot fails without false success output', t => {
  const directory = fixture(t);
  const path = join(directory, 'demo-replay-output.json');
  const output = JSON.parse(readFileSync(path, 'utf8'));
  output.manualReplay.executions.audit = 1;
  writeFileSync(path, JSON.stringify(output, null, 2) + '\n');
  const result = verify(directory);
  assert.equal(result.status, 1);
  assert.match(result.stderr, /snapshot mismatch/);
  assert.equal(result.stdout, '');
});
test('matching stdout cannot hide a failed replay demo process', t => {
  const directory = fixture(t);
  const snapshot = readFileSync(join(directory, 'demo-replay-output.json'), 'utf8');
  writeFileSync(join(directory, 'demo-replay.mjs'), `process.stdout.write(${JSON.stringify(snapshot)}); process.exitCode = 7;\n`);
  const result = verify(directory);
  assert.equal(result.status, 1);
  assert.match(result.stderr, /demo-replay.mjs/);
  assert.equal(result.stdout, '');
});

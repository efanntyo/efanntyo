import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { spawnSync } from 'node:child_process';
import { fileURLToPath } from 'node:url';
for (const [script, snapshot] of [['demo.mjs', 'demo-output.json'], ['demo-replay.mjs', 'demo-replay-output.json'], ['demo-ledger.mjs', 'demo-ledger-output.json']]) {
  const result = spawnSync(process.execPath, [fileURLToPath(new URL(script, import.meta.url))], { encoding: 'utf8', timeout: 10000 });
  assert.equal(result.status, 0, `${script}: ${result.stderr}`);
  assert.equal(result.stdout, readFileSync(new URL(snapshot, import.meta.url), 'utf8'), `${script}: snapshot mismatch`);
}
console.log('PASS: all three real demo subprocesses match the committed outputs');

/** Local read-only plan export. No receipt/reservation changes or application step. */
import { constants, openSync, closeSync, fstatSync, readSync, mkdtempSync, writeFileSync, linkSync, rmSync } from 'node:fs';
import { resolve, dirname, join } from 'node:path';
import { planReconciliation } from './src/reconcile-plan.mts';
const LIMIT = 1024 * 1024;
const usage = 'Usage: node plan-reconciliation.mjs --database FILE --event ID --request JSON_FILE [--output NEW_FILE]';
function argumentsFor(argv) {
  const args = new Map(), allowed = ['--database', '--event', '--request', '--output'];
  if (argv.length % 2) throw new Error('arguments');
  for (let i = 0; i < argv.length; i += 2) {
    const key = argv[i], value = argv[i + 1];
    if (!allowed.includes(key) || args.has(key) || !value || value.startsWith('--')) throw new Error('arguments');
    args.set(key, value);
  }
  if (['--database', '--event', '--request'].some(key => !args.has(key))) throw new Error('arguments');
  return args;
}
function exactKeys(value, names) {
  return value && typeof value === 'object' && !Array.isArray(value)
    && Object.keys(value).sort().join(',') === [...names].sort().join(',');
}
function readRequest(path) {
  // POSIX FIFO open must not wait for a writer before fstat can reject it.
  const fd = openSync(path, constants.O_RDONLY | (constants.O_NONBLOCK ?? 0));
  try {
    if (!fstatSync(fd).isFile()) throw new Error('regular evidence file required');
    const buffer = Buffer.alloc(LIMIT + 1); let count = 0;
    while (count < buffer.length) {
      const bytes = readSync(fd, buffer, count, buffer.length - count, null);
      if (!bytes) break;
      count += bytes;
    }
    if (count > LIMIT) throw new Error('evidence too large');
    const request = JSON.parse(new TextDecoder('utf-8', { fatal: true }).decode(buffer.subarray(0, count)));
    if (!exactKeys(request, ['actor', 'note', 'observations']) || !Array.isArray(request.observations)
        || request.observations.some(item => !exactKeys(item, ['handlerId', 'decision', 'evidence']))) throw new Error('request keys');
    return request;
  } finally { closeSync(fd); }
}
function publishNew(path, bytes) {
  const target = resolve(path), directory = mkdtempSync(join(dirname(target), '.reconciliation-plan-'));
  try {
    const staged = join(directory, 'plan.json');
    writeFileSync(staged, bytes, { flag: 'wx', mode: 0o600 });
    linkSync(staged, target); // Same-filesystem, atomic no-replace publication of complete JSON.
  } finally { rmSync(directory, { recursive: true, force: true }); }
}
function fail(message) { process.stderr.write(`${message}\n`); process.exitCode = 1; }
function main() {
  const argv = process.argv.slice(2);
  if (argv.length === 1 && argv[0] === '--help') { console.log(usage); return; }
  let args, request, plan;
  try { args = argumentsFor(argv); } catch { fail(usage); return; }
  try { request = readRequest(args.get('--request')); } catch { fail('Unable to read a valid bounded UTF-8 evidence request.'); return; }
  try { plan = planReconciliation(args.get('--database'), args.get('--event'), request); }
  catch { fail('Unable to validate this event/database and evidence; no receipt or reservation changed.'); return; }
  const serialized = JSON.stringify(plan, null, 2) + '\n';
  if (args.has('--output')) {
    try { publishNew(args.get('--output'), serialized); }
    catch (error) { fail(error?.code === 'EEXIST' ? 'Output already exists; original file retained.' : 'Unable to publish a new plan file.'); return; }
    console.log(JSON.stringify({ written: true, mode: plan.mode, status: plan.status, requiresQuiescence: plan.requiresQuiescence }));
  } else process.stdout.write(serialized);
  process.exitCode = plan.status === 'blocked_unknown' ? 2 : 0;
}
main();

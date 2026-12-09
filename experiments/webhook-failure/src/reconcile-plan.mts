/** Read-only operator evidence planning; no reservation release, receipts or handler effects. */
import { DatabaseSync } from 'node:sqlite';
import { createHash } from 'node:crypto';
import { receiptEvidenceFromRow } from './inspect-replay.mts';
import { prepareReplay } from './replay.mts';
import { REPLAY_APPLICATION, REPLAY_SCHEMA_VERSION } from './replay-schema.mts';

export type ObservationDecision = 'confirmed_completed' | 'confirmed_not_completed' | 'unknown';
export interface HandlerObservation {
  readonly handlerId: string;
  readonly decision: ObservationDecision;
  readonly evidence: string;
}
export interface ReconciliationRequest {
  readonly actor: string;
  readonly note: string;
  readonly observations: readonly HandlerObservation[];
}
export interface ReconciliationPlan {
  readonly version: 1;
  readonly mode: 'plan_only';
  readonly eventId: string;
  readonly expectedStateSha256: string;
  readonly actor: string;
  readonly note: string;
  readonly status: 'planned' | 'blocked_unknown';
  readonly requiresQuiescence: true;
  readonly originalCompleted: readonly string[];
  readonly proposedCompleted: readonly string[];
  readonly replayable: readonly string[];
  readonly unresolved: readonly string[];
  readonly observations: readonly HandlerObservation[];
}
function text(value: unknown, maximum: number): value is string {
  return typeof value === 'string' && value.length > 0 && value.length <= maximum && value.trim() === value;
}

export function planReconciliation(path: string, eventId: string, request: ReconciliationRequest): ReconciliationPlan {
  if (!text(path, 4096) || path === ':memory:' || !text(eventId, 512)) throw new TypeError('existing local file and valid event ID required');
  if (!request || !text(request.actor, 128) || !text(request.note, 2048) || !Array.isArray(request.observations)) throw new TypeError('actor, note and observation array required');
  // Copy before reading state. These are local operator assertions, not verified side-effect proofs.
  const actor = request.actor, note = request.note;
  const observations = Array.from(request.observations, item => {
    if (!item || !text(item.handlerId, 512) || !text(item.evidence, 2048)
        || !['confirmed_completed', 'confirmed_not_completed', 'unknown'].includes(item.decision)) throw new TypeError('valid handler decision and evidence required');
    return Object.freeze({ handlerId: item.handlerId, decision: item.decision, evidence: item.evidence });
  });
  const db = new DatabaseSync(path, { readOnly: true });
  try {
    db.exec('BEGIN');
    if (db.prepare('PRAGMA application_id').get()?.application_id !== REPLAY_APPLICATION
        || db.prepare('PRAGMA user_version').get()?.user_version !== REPLAY_SCHEMA_VERSION) throw new Error('unrecognized replay database or schema version');
    const row = db.prepare('SELECT signature, plan, completed, active, owner FROM replay_events WHERE id = ?').get(eventId);
    if (!row) throw new Error('event not found');
    const receipt = receiptEvidenceFromRow(row, eventId);
    if (receipt.state !== 'reserved') throw new Error('only reserved events need interruption planning');
    const ids = JSON.parse(row.plan as string) as string[]; // Validated by the shared row validator.
    try {
      if (typeof row.signature !== 'string') throw new Error();
      const identity: unknown = JSON.parse(row.signature);
      if (!Array.isArray(identity) || identity.length !== 2 || typeof identity[0] !== 'string') throw new Error();
      const canonical = prepareReplay({ id: eventId, type: identity[0], payload: identity[1] }, ids.map(id => ({ id, run() {} })));
      if (canonical.signature !== row.signature || canonical.plan !== row.plan) throw new Error();
    } catch { throw new Error('invalid stored event identity'); }
    const byId = new Map(observations.map(item => [item.handlerId, item]));
    if (byId.size !== observations.length || byId.size !== receipt.pending.length
        || [...byId.keys()].some(id => !receipt.pending.includes(id))) throw new Error('provide exactly one observation for each pending handler');
    const ordered = receipt.pending.map(id => byId.get(id)!);
    const unresolved = ordered.filter(o => o.decision === 'unknown').map(o => o.handlerId);
    const done = new Set([...receipt.completed, ...ordered.filter(o => o.decision === 'confirmed_completed').map(o => o.handlerId)]);
    const expectedStateSha256 = createHash('sha256').update(JSON.stringify([
      'reconciliation-row-v1', eventId, row.signature, row.plan, row.completed, row.active, row.owner,
    ])).digest('hex');
    db.exec('COMMIT');
    return Object.freeze({ version: 1, mode: 'plan_only', eventId, expectedStateSha256, actor, note,
      status: unresolved.length ? 'blocked_unknown' : 'planned', requiresQuiescence: true,
      originalCompleted: receipt.completed, proposedCompleted: Object.freeze(ids.filter(id => done.has(id))),
      replayable: Object.freeze(ordered.filter(o => o.decision === 'confirmed_not_completed').map(o => o.handlerId)),
      unresolved: Object.freeze(unresolved), observations: Object.freeze(ordered) });
  } finally { db.close(); }
}

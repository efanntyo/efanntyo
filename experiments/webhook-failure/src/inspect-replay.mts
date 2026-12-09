/** Read-only local receipt evidence; no reservation release or side-effect inference. */
import { DatabaseSync } from 'node:sqlite';
import { REPLAY_APPLICATION, REPLAY_SCHEMA_VERSION } from './replay-schema.mts';

export interface ReceiptInspection {
  readonly eventId: string;
  readonly state: 'reserved' | 'settled';
  readonly completed: readonly string[];
  /** No committed success receipt; a side effect might nevertheless have occurred. */
  readonly pending: readonly string[];
}
function ids(value: unknown): string[] {
  if (typeof value !== 'string') throw new Error('invalid stored handler list');
  const parsed: unknown = JSON.parse(value);
  if (!Array.isArray(parsed) || parsed.some(id => typeof id !== 'string' || !id || id.trim() !== id)
      || new Set(parsed).size !== parsed.length) throw new Error('invalid stored handler list');
  return parsed as string[];
}

export function inspectReplay(path: string, eventId: string): ReceiptInspection | null {
  if (typeof path !== 'string' || !path.trim() || path === ':memory:') throw new TypeError('existing local database file required');
  if (typeof eventId !== 'string' || !eventId || eventId.trim() !== eventId) throw new TypeError('valid event ID required');
  const db = new DatabaseSync(path, { readOnly: true });
  try {
    if (db.prepare('PRAGMA application_id').get()?.application_id !== REPLAY_APPLICATION
        || db.prepare('PRAGMA user_version').get()?.user_version !== REPLAY_SCHEMA_VERSION) {
      throw new Error('unrecognized replay database or schema version');
    }
    // One SELECT gives a coherent row even while a different connection progresses.
    const row = db.prepare('SELECT plan, completed, active, owner FROM replay_events WHERE id = ?').get(eventId);
    if (!row) return null;
    return receiptEvidenceFromRow(row, eventId);
  } finally { db.close(); }
}

/** Shared row validation; callers obtain their own coherent SQLite snapshot. */
export function receiptEvidenceFromRow(row: Record<string, unknown>, eventId: string): ReceiptInspection {
  const plan = ids(row.plan), completed = ids(row.completed);
  if (completed.some(id => !plan.includes(id))
      || !(row.active === 0 && row.owner === null
        || row.active === 1 && typeof row.owner === 'string' && row.owner.length > 0)) {
    throw new Error('inconsistent stored receipt state');
  }
  const done = new Set(completed);
  return Object.freeze({ eventId, state: row.active === 1 ? 'reserved' : 'settled',
    completed: Object.freeze(plan.filter(id => done.has(id))),
    pending: Object.freeze(plan.filter(id => !done.has(id))) });
}

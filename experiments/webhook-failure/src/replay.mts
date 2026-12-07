/** Original bounded, process-local replay ledger. No durable side-effect guarantee. */
import { dispatch, prepare } from './dispatch.mts';
import type { Handler, SyntheticEvent } from './dispatch.mts';

type Receipt = { signature: string; plan: string; completed: Set<string>; active: boolean };
export interface ReplayResult { readonly executed: readonly string[]; readonly skipped: readonly string[] }
export class ReplayConflict extends Error {}
export class ReplayBusy extends Error {}
export class ReplayCapacity extends Error {}

/** Shared validated immutable input and canonical identity for both ledger adapters. */
export function prepareReplay(event: SyntheticEvent, handlers: readonly Handler[]) {
  const input = prepare(event, handlers);
  const payload = jsonSnapshot(input.event.payload);
  const delivered = Object.freeze({ ...input.event, payload });
  return { event: delivered, handlers: input.handlers,
    signature: JSON.stringify([delivered.type, payload]),
    plan: JSON.stringify(input.handlers.map(h => h.id)) };
}

/** Copy JSON data without coercion/toJSON; sort object keys and freeze every container. */
function jsonSnapshot(value: unknown, ancestors = new Set<object>()): unknown {
  if (value === null || typeof value === 'string' || typeof value === 'boolean') return value;
  if (typeof value === 'number' && Number.isFinite(value)) return value;
  if (typeof value !== 'object' || value === null) throw new TypeError('payload must contain only finite JSON values');
  if (ancestors.has(value)) throw new TypeError('payload must not contain cycles');
  const proto = Object.getPrototypeOf(value);
  if (!Array.isArray(value) && proto !== Object.prototype && proto !== null) throw new TypeError('payload objects must be plain JSON objects');
  ancestors.add(value);
  try {
    if (Array.isArray(value)) {
      const keys = Reflect.ownKeys(value);
      if (keys.length !== value.length + 1) throw new TypeError('payload arrays must be dense without extra properties');
      const copy = Array.from({ length: value.length }, (_, i) => {
        const descriptor = Object.getOwnPropertyDescriptor(value, String(i));
        if (!descriptor || !('value' in descriptor)) throw new TypeError('payload accessors/array holes are unsupported');
        return jsonSnapshot(descriptor.value, ancestors);
      });
      return Object.freeze(copy);
    }
    const copy = Object.create(null) as Record<string, unknown>;
    const keys = Reflect.ownKeys(value);
    if (keys.some(key => typeof key !== 'string')) throw new TypeError('payload symbol keys are unsupported');
    for (const key of (keys as string[]).sort()) {
      const descriptor = Object.getOwnPropertyDescriptor(value, key)!;
      if (!descriptor.enumerable || !('value' in descriptor)) throw new TypeError('payload accessors/nonenumerable properties are unsupported');
      copy[key] = jsonSnapshot(descriptor.value, ancestors);
    }
    return Object.freeze(copy);
  } finally { ancestors.delete(value); }
}

export class MemoryReplay {
  #receipts = new Map<string, Receipt>();
  #maxEvents: number;
  constructor(maxEvents = 1000) {
    if (!Number.isSafeInteger(maxEvents) || maxEvents < 1) throw new TypeError('maxEvents must be a positive safe integer');
    this.#maxEvents = maxEvents;
  }

  async deliver(event: SyntheticEvent, handlers: readonly Handler[]): Promise<ReplayResult> {
    const input = prepareReplay(event, handlers);
    const delivered = input.event;
    const { signature, plan } = input;
    let receipt = this.#receipts.get(delivered.id);
    if (receipt) {
      if (receipt.signature !== signature || receipt.plan !== plan) throw new ReplayConflict('event id conflicts with its recorded type, payload or ordered handler IDs');
      if (receipt.active) throw new ReplayBusy('event is already executing in this ledger');
    } else {
      if (this.#receipts.size >= this.#maxEvents) throw new ReplayCapacity('ledger is full; existing receipts are retained');
      receipt = { signature, plan, completed: new Set(), active: false };
      this.#receipts.set(delivered.id, receipt);
    }
    const record = receipt;
    const skipped = input.handlers.filter(h => record.completed.has(h.id)).map(h => h.id);
    const pending = input.handlers.filter(h => !record.completed.has(h.id));
    // Reserve synchronously before the first await; no overlapping attempt can run the same event.
    record.active = true;
    try {
      await dispatch(delivered, pending.map(handler => ({ id: handler.id, async run(e) {
        await handler.run(e);
        record.completed.add(handler.id);
      } })));
      return Object.freeze({ executed: Object.freeze(pending.map(h => h.id)), skipped: Object.freeze(skipped) });
    } finally { record.active = false; }
  }
}

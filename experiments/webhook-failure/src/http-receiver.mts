/** Original synthetic transport; loopback only, no public webhook authentication. */
import { createServer } from 'node:http';
import type { Server } from 'node:http';
import { DispatchFailure, prepare } from './dispatch.mts';
import type { Handler, SyntheticEvent } from './dispatch.mts';
import { MemoryReplay, prepareReplay, ReplayBusy, ReplayCapacity, ReplayConflict } from './replay.mts';
import type { ReplayResult } from './replay.mts';
interface Ledger { deliver(event: SyntheticEvent, handlers: readonly Handler[]): Promise<ReplayResult> }
class RequestFailure extends Error {
  readonly status: number;
  readonly code: string;
  constructor(status: number, code: string) { super(code); this.status = status; this.code = code; }
}
/** Bind only IPv4 loopback, ephemeral port. Caller owns injected ledger lifecycle. */
export async function startReceiver(handlers: readonly Handler[], ledger: Ledger = new MemoryReplay(), maxBytes = 16384): Promise<{ server: Server; url: string }> {
  if (!Number.isSafeInteger(maxBytes) || maxBytes < 1) throw new TypeError('maxBytes must be a positive safe integer');
  const snapshot = prepare({ id: 'setup', type: 'setup', payload: null }, handlers).handlers;
  const server = createServer(async (request, response) => {
    const send = (status: number, body: unknown) => {
      if (response.destroyed) return;
      response.writeHead(status, { 'Content-Type': 'application/json', 'Cache-Control': 'no-store', Connection: 'close' });
      response.end(JSON.stringify(body));
    };
    try {
      if (request.url !== '/events') throw new RequestFailure(404, 'not_found');
      if (request.method !== 'POST') throw new RequestFailure(405, 'method_not_allowed');
      if (request.headers['content-type']?.split(';')[0]?.trim().toLowerCase() !== 'application/json') throw new RequestFailure(415, 'json_required');
      if (request.headers['content-encoding'] && request.headers['content-encoding'] !== 'identity') throw new RequestFailure(415, 'encoding_unsupported');
      const chunks: Buffer[] = [];
      let length = 0;
      for await (const chunk of request.iterator({ destroyOnReturn: false })) {
        const bytes = Buffer.from(chunk);
        length += bytes.length;
        if (length > maxBytes) throw new RequestFailure(413, 'body_too_large');
        chunks.push(bytes);
      }
      let input: ReturnType<typeof prepareReplay>;
      try {
        const text = new TextDecoder('utf-8', { fatal: true }).decode(Buffer.concat(chunks));
        const value: unknown = JSON.parse(text);
        if (!value || typeof value !== 'object' || Array.isArray(value)) throw new TypeError();
        const record = value as Record<string, unknown>;
        if (Object.keys(record).sort().join(',') !== 'id,payload,type') throw new TypeError();
        input = prepareReplay(record as unknown as SyntheticEvent, snapshot);
      } catch { throw new RequestFailure(400, 'invalid_event'); }
      send(200, await ledger.deliver(input.event, input.handlers));
    } catch (error) {
      request.resume(); // Drain rejected input while the close response is flushed.
      if (error instanceof RequestFailure) send(error.status, { error: error.code });
      else if (error instanceof ReplayConflict) send(409, { error: 'event_conflict' });
      else if (error instanceof ReplayBusy) send(409, { error: 'event_busy' });
      else if (error instanceof ReplayCapacity) send(503, { error: 'ledger_full' });
      else if (error instanceof DispatchFailure) send(503, { error: 'handlers_failed', failed: error.failures.map(f => f.handlerId) });
      else send(500, { error: 'internal_error' });
    }
  });
  server.requestTimeout = 5000;
  server.headersTimeout = 5000;
  await new Promise<void>((resolve, reject) => {
    server.once('error', reject);
    server.listen(0, '127.0.0.1', () => { server.off('error', reject); resolve(); });
  });
  const address = server.address();
  if (!address || typeof address === 'string') throw new Error('missing receiver address');
  return { server, url: `http://127.0.0.1:${address.port}/events` };
}

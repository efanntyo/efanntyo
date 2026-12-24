// Original synthetic control for nodejs/undici#6452; see the adjacent evidence guide.
// Uses the upstream MIT runtime externally; no upstream source is bundled here.
const assert = require('node:assert/strict')
const { createServer } = require('node:http')
const { once, EventEmitter } = require('node:events')
const undiciRoot = process.env.UNDICI_ROOT || 'undici'
const { Agent, interceptors, request, cacheStores } = require(undiciRoot)

async function main () {
  let hits = 0
  const server = createServer((req, res) => {
    hits++
    res.setHeader('etag', '"synthetic-6452"')
    if (req.headers['if-none-match']) {
      res.writeHead(304, { 'cache-control': 'public, max-age=60', 'content-length': '3', 'x-revision': 'fresh' })
      res.end()
    } else {
      res.writeHead(200, { 'cache-control': 'public, max-age=0, stale-while-revalidate=60', 'x-revision': 'initial' })
      res.write('a') // Deliberately chunked: no stored Content-Length.
      res.end('sd')
    }
  })
  const events = new EventEmitter()
  class ObservedStore extends cacheStores.MemoryCacheStore {
    createWriteStream (...args) {
      const stream = super.createWriteStream(...args)
      stream?.once('finish', () => events.emit('stored'))
      return stream
    }
  }
  const dispatcher = new Agent().compose(interceptors.cache({ store: new ObservedStore() }))
  server.listen(0, '127.0.0.1')
  await once(server, 'listening')
  try {
    const rows = []
    for (let i = 0; i < 3; i++) {
      const stored = i < 2 ? once(events, 'stored', { signal: AbortSignal.timeout(3000) }) : undefined
      const response = await request(`http://127.0.0.1:${server.address().port}/`, { dispatcher, headersTimeout: 2000, bodyTimeout: 2000 })
      const body = await response.body.text()
      if (stored) await stored
      rows.push({ status: response.statusCode, length: response.headers['content-length'] ?? null, revision: response.headers['x-revision'], body, hits })
    }
    console.log(JSON.stringify({ node: process.version, undici: require(undiciRoot + '/package.json').version, rows }, null, 2))
    assert.deepEqual(rows.map(x => x.body), ['asd', 'asd', 'asd'])
    assert.deepEqual(rows.map(x => x.revision), ['initial', 'initial', 'fresh'])
    assert.deepEqual(rows.map(x => x.hits), [1, 2, 2])

    assert.deepEqual(rows.map(x => x.length), [null, null, null])
  } finally {
    await dispatcher.close()
    server.closeAllConnections()
    await new Promise(resolve => server.close(resolve))
  }
}
main().catch(error => { console.error(error.message); process.exitCode = 1 })

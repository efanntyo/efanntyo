// SPDX-License-Identifier: MIT. Original local control harness; no Undici source copied.
// Original loopback control harness; uses unmodified official Undici checkout.
const assert = require('node:assert/strict')
const { createServer } = require('node:http')
const { createHash } = require('node:crypto')
const { once } = require('node:events')
const checkout = require('node:path').resolve(process.argv[2] || '.')
const { WebSocket } = require(checkout)
const source = require('node:child_process').execFileSync('git', ['-C', checkout, 'rev-parse', 'HEAD'], {encoding:'utf8'}).trim()
const frame = (first, bytes) => Buffer.concat([Buffer.from([first, bytes.length]), bytes])
async function probe(name, invalid) {
  let socket
  const server = createServer()
  server.on('upgrade', (req, peer) => {
    socket = peer
    peer.on('error', () => {})
    const accept = createHash('sha1').update(req.headers['sec-websocket-key']+'258EAFA5-E914-47DA-95CA-C5AB0DC85B11').digest('base64')
    peer.write('HTTP/1.1 101 Switching Protocols\r\nUpgrade: websocket\r\nConnection: Upgrade\r\nSec-WebSocket-Accept: '+accept+'\r\n\r\n')
  })
  server.listen(0,'127.0.0.1')
  await once(server,'listening')
  const events=[]
  let timer
  try {
    const ws = new WebSocket('ws://127.0.0.1:'+server.address().port)
    ws.addEventListener('message', e => events.push('message:'+e.data))
    ws.addEventListener('error', () => events.push('error'))
    await new Promise((resolve,reject) => {
      timer=setTimeout(()=>reject(new Error('timeout')),3000)
      ws.addEventListener('open',()=>socket.write(Buffer.concat([frame(0x81,Buffer.from('m1')),invalid,frame(0x81,Buffer.from('m2'))])))
      ws.addEventListener('close',e=>{events.push('close:'+e.code);resolve()})
    })
    return {name,events}
  } finally {
    clearTimeout(timer)
    socket?.destroy()
    await new Promise(resolve=>server.close(resolve))
  }
}
;(async()=>{
 const rows=[]
 for (const [name, invalid] of [
  ['invalid-utf8',frame(0x81,Buffer.from([0xff]))],
  ['reserved-opcode',frame(0x83,Buffer.from('x'))],
  ['unnegotiated-rsv1',frame(0xc1,Buffer.from('x'))],
  ['invalid-close-code',frame(0x88,Buffer.from([0x03,0xe7]))]
 ]) {
   for (let repetition=1; repetition<=3; repetition++) {
     const row=await probe(name,invalid)
     const expected=name==='invalid-utf8' ? ['message:m1','error','message:m2','close:1006'] : ['message:m1','error','close:1006']
     assert.deepEqual(row.events,expected)
     rows.push({...row,repetition})
   }
 }
 console.log(JSON.stringify({node:process.version,source,undici:require(require('node:path').join(checkout,'package.json')).version,rows},null,2))
})().catch(e=>{console.error(e);process.exitCode=1})

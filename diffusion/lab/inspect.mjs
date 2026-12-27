// Read only the central directory and a short prefix of one numeric NPY
// array at a time. No tensor is evaluated or sent to the rendering path.
export function inspectCheckpoint(bytes) {
  const view = new DataView(bytes.buffer, bytes.byteOffset, bytes.byteLength)
  const u16 = (i) => view.getUint16(i, true),
    u32 = (i) => view.getUint32(i, true)
  const decoder = new TextDecoder()
  let end = bytes.length - 22
  while (end >= Math.max(0, bytes.length - 65557)) {
    if (u32(end) === 0x06054b50 && end + 22 + u16(end + 20) === bytes.length) break
    --end
  }
  if (end < 0 || u32(end) !== 0x06054b50) throw Error('Missing ZIP directory')
  const n = u16(end + 10)
  if (n > 1024) throw Error('Unexpected checkpoint size')
  const entries = []
  let at = u32(end + 16)
  for (let k = 0; k < n; k++) {
    if (u32(at) !== 0x02014b50) throw Error('Bad ZIP record')
    const len = u16(at + 28),
      method = u16(at + 10),
      compressed = u32(at + 20),
      size = u32(at + 24)
    const file = decoder.decode(bytes.subarray(at + 46, at + 46 + len))
    const offset = u32(at + 42)
    at += 46 + len + u16(at + 30) + u16(at + 32)
    if (!file.endsWith('.npy') || ![0, 8].includes(method)) continue
    if (u32(offset) !== 0x04034b50) throw Error('Bad local record')
    const data = offset + 30 + u16(offset + 26) + u16(offset + 28)
    if (data + compressed > end) throw Error('Truncated ZIP entry')
    entries.push({ name: file.slice(0, -4), data, size, compressed, method })
  }
  async function read(item) {
    const slice = bytes.subarray(item.data, item.data + item.compressed)
    let data = slice
    if (item.method === 8) {
      const stream = new Blob([slice]).stream().pipeThrough(new DecompressionStream('deflate-raw'))
      const reader = stream.getReader()
      data = new Uint8Array(Math.min(2048, item.size))
      let filled = 0
      try {
        while (filled < data.length) {
          const { done, value } = await reader.read()
          if (done) break
          const part = value.subarray(0, data.length - filled)
          data.set(part, filled)
          filled += part.length
        }
      } finally {
        await reader.cancel()
      }
      data = data.subarray(0, filled)
    }
    const d = new DataView(data.buffer, data.byteOffset, data.byteLength)
    if (data[0] !== 147 || decoder.decode(data.subarray(1, 6)) !== 'NUMPY') throw Error('Bad array header')
    const start = data[6] === 1 ? 10 : 12
    const length = start === 10 ? d.getUint16(8, true) : d.getUint32(8, true)
    const header = decoder.decode(data.subarray(start, start + length))
    const dtype = header.match(/'descr':\s*'([<>|=][fiu]\d)'/)?.[1]
    const dimensions = header.match(/'shape':\s*\(([\d, ]+)\)/)?.[1]
    if (!dimensions || !dtype) throw Error('Unsupported array')
    const shape = dimensions
      .split(',')
      .map((s) => s.trim())
      .filter(Boolean)
      .map(Number)
    const type = { f: 'Float', i: 'Int', u: 'Uint' }[dtype[1]] + 8 * Number(dtype[2])
    const get = 'get' + type
    if (typeof d[get] !== 'function') throw Error('Unsupported type')
    const stride = Number(dtype[2]),
      values = []
    for (let i = start + length; i + stride <= data.length && values.length < 16; i += stride)
      values.push(d[get](i, dtype[0] !== '>'))
    return { shape, type, values }
  }
  return { entries, read }
}

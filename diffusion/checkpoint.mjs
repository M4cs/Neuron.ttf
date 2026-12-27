// A font's runtime program is GSUB. These optional, private tables make it
// possible to recover and check the original training checkpoint, too.
import fs from 'node:fs'
import { createHash } from 'node:crypto'
import { sfnt, invariant } from '../glyph/binary.mjs'

export function withCheckpoint(font, bytes, directory) {
    if (process.argv.includes('--lean')) return bytes
    const input = Buffer.from(bytes)
    const tables = {}
    for (let i = 0; i < input.readUInt16BE(4); i++) {
        const at = 12 + 16 * i
        const tag = input.toString('ascii', at, at + 4)
        const off = input.readUInt32BE(at + 8)
        const len = input.readUInt32BE(at + 12)
        tables[tag] = input.subarray(off, off + len)
    }
    // sfnt() recomputes checkSumAdjustment after it writes a fresh directory.
    tables.head.writeUInt32BE(0, 8)
    const data = file => fs.readFileSync(directory + file)
    const json = file => JSON.parse(data(file))
    const sha = buffer => createHash('sha256').update(buffer).digest('hex')
    const weights = data('weights.npz')
    const reverse = data('reverse.u8')
    const training = json('training.json')
    const spec = json('spec.json')
    const rows = spec.stencils ? spec.conditions * spec.stencils * spec.steps :
        spec.subjects.length * spec.w * spec.h * spec.steps * spec.symbols ** 3
    invariant(rows * (spec.symbols - 1) === reverse.length, 'Inconsistent CDF size')
    const manifest = {
        format: 1, name: font.title, checkpoint: 'DIFW', dtype: 'npz',
        reverseSha256: sha(reverse), weightsSha256: sha(weights),
        samplerSha256: sha(tables.GSUB), rows, training, spec
    }
    tables.DIFW = weights
    tables.DIFS = Buffer.from(JSON.stringify(manifest), 'utf8')
    font.sizes.DIFW = tables.DIFW.length
    font.sizes.DIFS = tables.DIFS.length
    return sfnt(tables)
}

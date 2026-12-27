/** Build a tiny parser-only test font. No inference or training data is embedded. */
import fs from 'node:fs'
import { fileURLToPath } from 'node:url'
import { range } from '../../glyph/binary.mjs'
import { Typeface } from '../../glyph/ttf.mjs'
import { Layout } from '../../glyph/layout.mjs'
import { readWords } from '../atlas/language.mjs'

process.chdir(fileURLToPath(new URL('.', import.meta.url)))
const vocab = JSON.parse(fs.readFileSync('out/vocab.json'))
const fallback = process.argv.includes('--fallback'),
  overlay = process.argv.includes('--overlay')
const mode = overlay ? 'combined' : fallback ? 'fallback' : 'core'
if (fallback || overlay) {
  const extra = JSON.parse(fs.readFileSync('out/fallback.json'))
  if (overlay) vocab.words = { ...extra, ...vocab.words }
  else vocab.words = extra
}
const f = new Typeface('ExpandedTest', 192, 108)
const l = new Layout()
const alloc = (k) => range(k).map(() => f.allocate())
const groups = readWords({ f, l, vocab, alloc })
f.picture([[1, 1, 1, 1, '#555555']])
const bytes = f.write(l.build(), null)
console.log(
  mode,
  Object.keys(vocab.words).length,
  'terms',
  bytes.length,
  'bytes',
  f.glyphs.length,
  'glyphs',
  l.items.length,
  'lookups',
)
fs.mkdirSync('check', { recursive: true })
fs.writeFileSync('check/' + mode + '.ttf', bytes)
fs.writeFileSync('check/' + mode + '-groups.json', JSON.stringify(groups))

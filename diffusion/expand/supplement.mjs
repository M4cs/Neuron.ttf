/**
 * Carefully selected supplementary Fluent flat emoji classes.
 * Input is pre-vendored static SVG data. See SOURCES.md and Microsoft license.
 */
import fs from 'node:fs'
import { art } from './studio.mjs'

const items = fs.readFileSync('data/fluent-selection.txt', 'utf8').trim().split(/\r?\n/)
const source = JSON.parse(fs.readFileSync('data/fluent-extra.json'))
for (const item of items) {
  if (item.startsWith('#')) continue
  const [term, ...aliases] = item.split('|'),
    [key, name = key] = term.split(':')
  const icon = source[key]
  if (!icon) throw Error('Missing Microsoft drawing ' + key)
  const { body, width, height, category } = icon
  const tier = category === 'Symbols' ? 5 : 4
  art.push({
    name,
    category,
    source: 'fluent',
    key,
    aliases,
    body,
    box: '0 0 ' + width + ' ' + height,
    scene: 'sky',
    altitude: 1,
    tier,
  })
}

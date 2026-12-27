// Rebuild the executable fonts with Node alone. The optional hosted transport
// step uses FontTools and Brotli. No network or runtime inference service.
import fs from 'node:fs'
import { spawnSync } from 'node:child_process'
import { fileURLToPath } from 'node:url'
import { createHash } from 'node:crypto'
process.chdir(fileURLToPath(new URL('.', import.meta.url)))
const args = process.argv.slice(2)
const editions = ['xl', 'hd', 'max']
const known = new Set([...editions, 'lite', 'ink', '--lab-only', '--fonts-only', '--compressed', '--classic', '--scalar'])
if (args.some(a => !known.has(a))) throw Error('Run node build.mjs [xl|hd|max|lite|ink] [--fonts-only|--lab-only] [--classic] [--compressed] [--scalar]')
const has = flag => args.includes('--' + flag)
if (has('lab-only') && has('fonts-only')) throw Error('Choose one stage or omit both flags.')
const run = (file, ...params) => {
    const result = spawnSync(file, params, { stdio: 'inherit' })
    if (result.error) throw result.error
    if (result.status !== 0) throw Error(file + ' failed (' + (result.signal || result.status) + ')')
}
const node = (name, ...args) => run(process.execPath, '--max-old-space-size=5500', 'diffusion/' + name + '.mjs', ...args)
const models = new Set(args.filter(a => !a.startsWith('--')))
if (!models.size) for (const name of editions) models.add(name)
if (has('classic')) { models.add('lite'); models.add('ink') }
for (const name of models) {
    const folder = 'diffusion/' + name + '/out/'
    const input = '--dir=' + folder
    if (!has('lab-only')) {
        if (editions.includes(name)) {
            node('engine/build', input, '--parser')
            node('engine/build', input, '--replay', ...(has('scalar') ? ['--scalar'] : []))
        } else node(name + '/build')
    }
    const font = folder + 'Neuron.ttf'
    if (fs.existsSync(font)) console.log(name, createHash('sha256').update(fs.readFileSync(font)).digest('hex'), font)
}
const selected = editions.filter(key => models.has(key))
if (!has('fonts-only') && selected.length) {
    const all = selected.length === editions.length
    const targets = all ? [editions] : selected.map(key => [key])
    for (const group of targets) {
        const out = all ? 'editions' : 'check-' + group[0]
        const shards = group.map(name => name === 'max' ? 5 : 3)
        if (has('compressed')) {
            const python = process.env.PYTHON || 'python'
            run(python, 'diffusion/multiscale/transport.py', ...group, '--out', out, ...(all ? [] : ['--single']))
        }
        node('lab/build', all ? '--editions=' + editions.join(',') : group[0], '--out=' + out,
            '--shards=' + shards.join(','), ...(has('compressed') ? ['--compressed', '--compact-proof'] : []))
    }
}

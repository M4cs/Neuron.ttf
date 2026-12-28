// One command from a clean checkout or an existing verified dataset.
import fs from 'node:fs'
import {fileURLToPath} from 'node:url'
import {execFileSync} from 'node:child_process'
process.chdir(fileURLToPath(new URL('.',import.meta.url)))
const run=(name,...args)=>execFileSync(process.execPath,[name,...args],{stdio:'inherit'})
if(!fs.existsSync('freeze.json'))throw Error('Use the source-controlled freeze.json. Refusing a new partition.')
run('split.mjs','--freeze')
run('generate.mjs',fs.existsSync('out/manifest.json')?'--check':'--write')
run('proof.mjs')

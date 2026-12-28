import {spawnSync} from 'node:child_process'
import {fileURLToPath} from 'node:url'
const cwd=fileURLToPath(new URL('.',import.meta.url))
const scripts=['build.mjs','build-objects.mjs','build-objects.mjs --extras','ramen.mjs']
if(process.argv.includes('--previews'))scripts.push('gallery.mjs','preview.mjs','preview.mjs --extras','preview.mjs --ramen')
for(const line of scripts){
 const run=spawnSync(process.execPath,line.split(' '),{cwd,stdio:'inherit'})
 if(run.error)throw run.error
 if(run.status!==0)process.exit(run.status||1)
}

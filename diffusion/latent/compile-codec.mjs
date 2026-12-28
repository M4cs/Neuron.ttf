import {proof} from './decoder.mjs'
import {fileURLToPath} from 'node:url'
process.chdir(fileURLToPath(new URL('.',import.meta.url)))
for(const dir of process.argv.slice(2)){
 proof(dir,true)
 proof(dir)
}

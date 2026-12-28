import {execFileSync} from 'node:child_process'
import {fileURLToPath} from 'node:url'
process.chdir(fileURLToPath(new URL('..',import.meta.url)))
const run=(tool,file)=>execFileSync(tool,[file],{stdio:'inherit',env:{...process.env,PYTHONDONTWRITEBYTECODE:'1'}})
const python=process.env.PYTHON||'python'
run(process.execPath,'reproduce.mjs')
run(python,'pose/run.py')
run(process.execPath,'pose/crosscheck.mjs')
run(python,'pose/tables.py')

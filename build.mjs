// Rebuild the two contemporary editions and their editable, offline labs.
// No packages, custom shaper, browser, or network required for this step.
import fs from 'node:fs'
import {spawnSync} from 'node:child_process'
import {fileURLToPath} from 'node:url'
import {createHash} from 'node:crypto'
process.chdir(fileURLToPath(new URL('.',import.meta.url)))
const args=process.argv.slice(2)
const known=new Set(['xl','hd','lite','ink','--lab-only','--fonts-only','--compressed','--classic','--scalar'])
if(args.some(a=>!known.has(a)))throw Error('Run node build.mjs [xl|hd|lite|ink] [--fonts-only|--lab-only] [--classic] [--compressed] [--scalar]')
if(args.includes('--lab-only')&&args.includes('--fonts-only'))throw Error('Choose the lab or the font, or omit the flag to build both.')
const run=(file,...params)=>{
    const result=spawnSync(process.execPath,['--max-old-space-size=4096','diffusion/'+file+'.mjs',...params],{stdio:'inherit'})
    if(result.error)throw result.error
    if(result.status!==0)throw Error(file+' failed ('+(result.signal||result.status)+')')
}
const models=args.filter(a=>!a.startsWith('--'))
if(!models.length)models.push('xl','hd')
if(args.includes('--classic'))models.push('lite','ink')
for(const model of new Set(models)){
    const dir='diffusion/'+model+'/out/'
    const hd=model==='hd',classic=model==='lite'||model==='ink'
    const filename=dir+'Neuron.ttf'
    if(classic){
        if(!args.includes('--lab-only'))run(model+'/build')
    }else{
        const input='--dir='+dir
        if(!args.includes('--lab-only')){
            run('engine/build',input,'--parser')
            run('engine/build',input,...(args.includes('--scalar')?['--scalar']:[]))
        }
        if(!args.includes('--fonts-only')){
            const cfg=hd?['--out=ultra','--title=Neuron Ultra','--alt-title=Neuron XL','--alt-online=../']:
                ['--out=out','--title=Neuron XL','--alt-title=Neuron Ultra','--alt-online=ultra/']
            run('lab/build',model,...cfg,'--prompt=a blue toad driving a car',...(args.includes('--compressed')?['--compressed']:[]))
        }
    }
    if(fs.existsSync(filename))console.log(model,createHash('sha256').update(fs.readFileSync(filename)).digest('hex'),filename)
}
// The offline edition switch resolves a sibling document. Keep both
// standalone HTML players and their proofs together in each output folder.
if(!args.includes('--fonts-only')&&models.includes('xl')&&models.includes('hd')){
    const a='diffusion/lab/out/',b='diffusion/lab/ultra/'
    for(const suffix of ['.html','-noJS.html']){
        fs.copyFileSync(b+'Neuron-Ultra'+suffix,a+'Neuron-Ultra'+suffix)
        fs.copyFileSync(a+'Neuron-XL'+suffix,b+'Neuron-XL'+suffix)
    }
    if(!args.includes('--compressed')){
        const label='Neuron-Ultra.ttf'
        fs.mkdirSync(a+'site/ultra',{recursive:true})
        for(const file of ['index.html','proof.html',label])
            fs.copyFileSync(b+'site/'+file,a+'site/ultra/'+file)
    }
}
if(args.includes('--compressed'))console.log('Run python diffusion/engine/transport.py to prepare both hosted players.')

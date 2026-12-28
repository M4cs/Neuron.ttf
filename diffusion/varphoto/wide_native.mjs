// An isolated compiler variant for the two-state six-region Harbor student.
// Use the same trained values. Factor repeated contextual rows into small
// tables whose inputs do not overlap. Only this process sees the new passes.
import {registerHooks} from 'node:module'
import path from 'node:path'
import fs from 'node:fs'
import {fileURLToPath} from 'node:url'

const studio = new URL('../latent/photography.mjs', import.meta.url)
const compiler = new URL('../latent/build.mjs', import.meta.url)
const target = path.resolve(process.argv[2])
if (!fs.existsSync(path.join(target, 'wide-plan.json'))) throw Error('No wide native plan')
for (const name of ['Latent.ttf', 'Latent.json', 'LatentTrace.ttf']) {
  if (fs.existsSync(path.join(target, name))) throw Error('Build in a fresh directory')
}

function compact(source) {
  function swap(from, until, patch) {
    const i = source.indexOf(from)
    const j = source.indexOf(until, i + from.length)
    if (i < 0 || j < 0 || source.indexOf(from, i + 1) !== -1) {
      throw Error('Unexpected compiler revision at ' + from)
    }
    source = source.slice(0, i) + patch + '\n ' + source.slice(j)
  }
  // The center node determines the two outside distributions. Reserve the
  // sides' input digits for those later tables in the typed lookup pool.
  swap('const even=multiplex?', 'for(let j=0;j<S;j++){', [
    'invariant(multiplex&&V===2&&S===6&&M===1&&ring.wings,"Expected binary Harbor model")',
    'const even=typedSingles(l,styles.map((k,i)=>[[rolls[1][0],ring.even[i][1].map(v=>nodes[v])]]))'
  ].join('\n '))
  // Factor the left conditional by its within-mode selection vector. Most
  // vectors are identical up to the base node ID. Group them exactly. A
  // second dispatch uses the already-known style to restore the base ID.
  // For the right conditional the center is to its left, allowing one pass.
  swap('drop(styles)', '// Duplicate the first code', [
    'const bits=pairs.slice(0,V),groups=new Map()',
    'function wing(i,d){',
    '  const row=ring.wings[i][d]',
    '  invariant(row.every(v=>Number.isInteger(v)&&Math.floor(v/V)===Math.floor(i/V)),"Conditional crossed a style")',
    '  return row',
    '}',
    'nodes.forEach((g,i)=>{',
    '  const key=wing(i,0).map(v=>v%V).join("")',
    '  if(!groups.has(key))groups.set(key,[])',
    '  groups.get(key).push(g)',
    '})',
    'run(l.add(8,[...groups].map(([key,ids])=>reverse(l,rolls[0],Array.from(key,d=>bits[+d]),[],[odd,ids]))))',
    'const left=typedSingles(l,styles.map((k,i)=>[[bits[0],nodes.slice(i*V,(i+1)*V)]]))',
    'run(scatter(l,styles[0],left,1))',
    'drop(styles)',
    'const right=typedSingles(l,nodes.map((g,i)=>[[rolls[2][0],wing(i,1).map(v=>nodes[v])]]))',
    'run(scatter(l,nodes[0],right,2))'
  ].join('\n '))
  // The first code must also appear after the last odd digit. Mark *only*
  // the first code so scatter can traverse the two intervening even nodes.
  // Pair IDs are still free at this point. No new glyphs are required.
  swap('run(l.add(6,nodes.map((k,i)=>l.rule([[last]]', '// In whole-scene mode', [
    'const seam=pairs.slice(0,U)',
    'run(l.add(8,[reverse(l,nodes,seam,[],[odd,nodes,odd,nodes,odd,[last]])]))',
    'run(scatter(l,seam[0],clone,6))',
    'run(table(l,seam[0],nodes))'
  ].join('\n '))
  // In an odd bridge, the left node identifies the style. The right node
  // contributes one bit. Combine that bit with the odd quantile, then
  // dispatch into exactly the same learned 2x2x32 array as before.
  swap('const reveal=range(small?', 'if(reuse){', [
    'run(l.add(8,range(V).map(j=>reverse(l,odd,intermediate.slice(j*32,(j+1)*32),[],[nodes.filter((_,i)=>i%V===j)]))))',
    'const bridges=typedSingles(l,nodes.map((g,i)=>[[intermediate[0],ring.bridge[i].flat().map(k=>nodes[k])]]))',
    'run(scatter(l,nodes[0],bridges,1))'
  ].join('\n '))
  return source
}

let patched = false
registerHooks({
  load(url, context, next) {
    if (url !== studio.href) return next(url, context)
    patched = true
    return {format:'module', source:compact(fs.readFileSync(studio, 'utf8')), shortCircuit:true}
  }
})
process.argv = [process.argv[0], fileURLToPath(compiler), target, target, '--layers', '--pair', '--trace']
await import(compiler.href)
if (!patched) throw Error('Compiler did not import the photographic model')

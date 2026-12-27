// A stress test for the grouped integer lowering. Both paths must agree
// even on repeated indices, short final groups, and signed extrema.
import assert from 'node:assert/strict'
import {lower,scalar} from './parts.mjs'
let next=891
const rand=()=>{next=(Math.imul(next,1664525)+1013904223)>>>0;return next>>>16}
for(const [K,D,amplitude] of [[36,64,3],[144,1136,1],[256,1904,2],[256,1904,127],[256,8,2]]){
    const weights=Buffer.alloc(D*K),bias=Buffer.alloc(K*2),bits=Buffer.alloc(8*D/8)
    for(let i=0;i<weights.length;i++)weights[i]=rand()%(2*amplitude+1)-amplitude
    for(let i=0;i<bias.length;i++)bias[i]=rand()&255
    bias.writeInt16LE(32767,0);bias.writeInt16LE(-32768,2)
    for(let i=0;i<bits.length;i++)bits[i]=rand()&255
    bits.fill(0,0,D/8);bits.fill(255,D/8,2*D/8)
    const rows=[0,1,7,0,3,1,2,6]
    for(let splits=2;splits<=5;splits++)for(const [bins,origin] of [[124,-17],[111,2]]){
        const args=[rows,weights,bias,bits,bins,origin,K,D,splits]
        assert.deepStrictEqual(lower(...args),scalar(...args))
    }
}
console.log('PASS 40 scalar / packed projection comparisons')

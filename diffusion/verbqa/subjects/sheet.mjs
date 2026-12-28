// Contact sheet generated from the actual indexed training rows, never from SVG.
import fs from 'node:fs'
import {fileURLToPath} from 'node:url'
import {PNG} from 'pngjs'
process.chdir(fileURLToPath(new URL('.',import.meta.url)))
const rows=JSON.parse(fs.readFileSync('out/subjects84.json'))
function sheet(items,columns,unit,name){
 const pitch=92,im=new PNG({width:pitch*columns*unit,height:pitch*Math.ceil(items.length/columns)*unit})
 for(let j=0;j<im.height;j++)for(let i=0;i<im.width;i++){
  const x=(i/unit)|0,y=(j/unit)|0
  const tx=x%pitch-4,ty=y%pitch-4
  const a=Math.floor(x/pitch),b=Math.floor(y/pitch)
  const entry=items[b*columns+a]
  const bg=((a+b)%2===0?[142,164,172]:[189,173,156])
  let c=bg
  if(entry&&tx>=0&&tx<84&&ty>=0&&ty<84)c=entry.palette[entry.plane[ty*84+tx]-1]||bg
  if(tx===-4||ty===-4)c=[43,39,57]
  const pos=(j*im.width+i)*4
  for(let channel=0;channel<3;channel++)im.data[pos+channel]=c[channel]
  im.data[pos+3]=255
 }
 fs.writeFileSync('out/'+name+'.png',PNG.sync.write(im))
}
const items=rows.map(({shape:[,palette,base],name})=>({palette,name,plane:Buffer.from(base,'base64')}))
sheet(items,8,2,'contact')
for(let i=3;i<items.length;i+=8)sheet(items.slice(i,i+8),4,3,'subjects-'+(1+(i-3)/8))
fs.writeFileSync('out/contact.txt',items.map((t,k)=>[(k/8|0)+1,k%8+1,t.name].join(' ')).join('\n')+'\n')

import {deflateSync} from 'node:zlib'
// RGB proof sheets use nearest-neighbor display. No PNG files are model inputs.
function integer(n){const b=Buffer.alloc(4);b.writeUInt32BE(n>>>0);return b}
function chunk(id,data){
 const body=Buffer.concat([Buffer.from(id),data]);let check=0xffffffff
 for(const byte of body){check^=byte;for(let i=0;i<8;i++)check=(check>>>1)^((check&1)*0xedb88320)}
 return Buffer.concat([integer(data.length),body,integer(~check)])
}
function serialize({width,height,data}){
 const stride=4*width,body=Buffer.alloc(height*(stride+1))
 for(let y=0;y<height;y++)data.copy(body,y*(stride+1)+1,stride*y,stride*(y+1))
 const params=Buffer.concat([integer(width),integer(height),Buffer.from([8,6,0,0,0])])
 return Buffer.concat([Buffer.from('89504e470d0a1a0a','hex'),chunk('IHDR',params),chunk('IDAT',deflateSync(body)),chunk('IEND',Buffer.alloc(0))])
}
import fs from 'node:fs'
import {palette} from './split.mjs'
export function board(columns,rows,zoom,gutter=3){
 const w=96*zoom,h=64*zoom
 const width=columns*(w+gutter)-gutter,height=rows*(h+gutter)-gutter
 const im={width,height,data:Buffer.alloc(4*width*height)}
 for(let j=0;j<im.data.length;j+=4){im.data[j]=20;im.data[j+1]=19;im.data[j+2]=32;im.data[j+3]=255}
 function add(index,src,pal=palette){
   const cx=index%columns,cy=(index/columns)|0
   for(let y=0;y<h;y++)for(let x=0;x<w;x++){
    const k=((x/zoom)|0)+96*((y/zoom)|0),[r,g,b]=pal[src[k]]
    const at=4*((cy*(h+gutter)+y)*im.width+cx*(w+gutter)+x)
    im.data[at]=r;im.data[at+1]=g;im.data[at+2]=b
   }
 }
 function save(name){fs.writeFileSync(name,serialize(im))}
 return {add,save}
}

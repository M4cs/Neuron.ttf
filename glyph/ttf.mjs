// Minimal TrueType outline and colour writer for the Glyph Arcade compiler.
// A drawing is an array of [x, y, width, height, '#rrggbb[aa]'] rectangles.
import {Bytes, sfnt, invariant} from './binary.mjs'
import {variationTables} from './playhead.mjs'
import {hudPNG,strike} from './bitmap.mjs'

function charMap(chars){
 const ids=[...chars.keys()].sort((a,b)=>a-b),n=ids.length+1
 const p=Math.floor(Math.log2(n)),m=(1<<p)*2
 const b=new Bytes()
 b.words([0,1,3,1]).u32(12)
 b.words([4,16+n*8,0,n*2,m,p,n*2-m])
 b.words(ids).u16(65535).u16(0).words(ids).u16(65535)
 b.words(ids.map(id=>chars.get(id)-id)).u16(1).zero(n*2)
 return b.finish()
}
function nameTable(name,slug,variable=false){
 const b=new Bytes(),strings=new Bytes()
 const fields=[[1,name],[2,'Regular'],[3,slug+';2.000'],[4,name],[5,'Version 2.000'],[6,slug+'-Regular']]
 if(variable)fields.push([256,'Play'])
 b.words([0,fields.length,6+12*fields.length])
 for(const [id,value] of fields){
    b.words([3,1,0x409,id,value.length*2,strings.length])
    for(let i=0;i<value.length;i++)strings.u16(value.charCodeAt(i))
 }
 return b.blob(strings.finish()).finish()
}
function os2(em,width){
 const b=new Bytes()
 b.words([4,width,400,5,0,650,600,0,75,650,600,0,350,50,250,0])
 b.zero(10).u32(1).zero(12).tag('GLYP')
 b.words([0xc0,32,126,em,0,0,em,0])
 b.u32(1).u32(0).words([Math.round(em/2),em,0,32,64])
 return b.finish()
}
function paintTables(pal,images){
 invariant(pal.length>0&&pal.length<=65535,'Colour palette is too large')
 const b=new Bytes()
 b.words([0,pal.length,1,pal.length]).u32(14).u16(0)
 for(const hex of pal){
    const n=Number.parseInt(hex.slice(1,7),16)
    b.u8(n).u8(n>>>8).u8(n>>>16).u8(hex.length===9?Number.parseInt(hex.slice(7),16):255)
 }
 const c=new Bytes(),layers=new Bytes(),n=images.length
 c.words([0,n]).u32(14).u32(14+n*6)
 const count=c.ref16()
 for(const [id,sheets] of images){
    c.words([id,layers.length/4,sheets.length])
    for(const [glyph,index] of sheets)layers.words([glyph,index])
 }
 c.set16(count,layers.length/4,'Too many colour layers. Reduce the palette or the number of frames.')
 return {COLR:c.blob(layers.finish()).finish(),CPAL:b.finish()}
}
function writeShape(rects,scale,em){
 // Encode clockwise contours using short TrueType deltas and repeated flags.
 const flags=[],xs=new Bytes(),ys=new Bytes()
 let x0=0,y0=0,xmin=32767,xmax=-32768,ymin=32767,ymax=-32768
 function delta(target,value,short,same){
    if(!value)return same
    if(Math.abs(value)<256){
       target.u8(Math.abs(value));return short|(value>0?same:0)
    }
    invariant(Math.abs(value)<32768,'Artwork coordinate exceeds TrueType delta range')
    target.u16(value);return 0
 }
 function xy(x,y){
    flags.push(1|delta(xs,x-x0,2,16)|delta(ys,y-y0,4,32));x0=x;y0=y
 }
 for(const [x,y,w,h] of rects){
    const L=x*scale,R=(x+w)*scale,T=em-y*scale,B=em-(y+h)*scale
    xmin=Math.min(xmin,L);xmax=Math.max(xmax,R)
    ymin=Math.min(ymin,B);ymax=Math.max(ymax,T)
    xy(L,T);xy(R,T);xy(R,B);xy(L,B)
 }
 const b=new Bytes(),bounds=[xmin,ymin,xmax,ymax]
 b.u16(rects.length).words(bounds)
 for(let i=0;i<rects.length;i++)b.u16(4*i+3)
 b.u16(0)
 for(let i=0;i<flags.length;i++){
    let end=i
    while(end+1<flags.length&&flags[end+1]===flags[i]&&end-i<255)end++
    if(i===end)b.u8(flags[i]);else b.u8(flags[i]|8).u8(end-i)
    i=end
 }
 b.blob(xs.finish()).blob(ys.finish()).align(2)
 return {bounds,bytes:b.finish(),count:rects.length}
}
export class Typeface {
 constructor(title,width,height,bitmapMode=false){
    this.strike=bitmapMode?new Map():null
    this.bitmapBytes=0
    this.title=title
    this.slug=title.replace(/[^a-zA-Z0-9]/g,'').slice(0,48)||'Game'
    this.w=width;this.h=height
    this.scale=Math.max(1,Math.ceil(1000/height))
    this.em=this.scale*height;this.advance=width*this.scale
    invariant(this.advance<30000,'Screen aspect ratio is too wide')
    this.glyphs=[];this.palette=new Map();this.images=[];this.chars=new Map()
    this.outlines=new Map()
    this.allocate();this.space=this.allocate();this.chars.set(32,this.space)
    this.end=this.allocate([],this.advance)
    this.mask=this.allocate([[0,0,1,1],[width-1,height-1,1,1]])
    // Alpha 1 keeps Skia from culling the two tiny corner marks when it batches colour glyphs.
    this.palette.set('#00000001',0)
 }
 allocate(rects=[],advance=0){
    const id=this.glyphs.length
    invariant(id<65534,'Too many glyphs for a TrueType font')
    this.glyphs.push({rects,advance})
    return id
 }
 picture(rects){
    const id=this.allocate([[0,0,this.w,this.h]])
    if(this.strike){
       const image=Array.isArray(rects)?hudPNG(Math.min(192,this.w),rects):rects
       this.bitmapBytes+=image.bytes.length
       invariant(this.bitmapBytes<=88*1024*1024,'Bitmap payload exceeds 88 MiB')
       this.strike.set(id,image)
       return id
    }
    const sheets=[[this.mask,0]]
    const map=new Map()
    for(const [x,y,w,h,col] of rects){
        if(!col||w<1||h<1)continue
        if(!this.palette.has(col))this.palette.set(col,this.palette.size)
        if(!map.has(col))map.set(col,[])
        map.get(col).push([x,y,w,h])
    }
    for(const [col,r] of map){
        const index=this.palette.get(col)
        for(let i=0;i<r.length;i+=2048){
            const piece=r.slice(i,i+2048),key=piece.join('|')
            if(!this.outlines.has(key))this.outlines.set(key,this.allocate(piece))
            sheets.push([this.outlines.get(key),index])
        }
    }
    this.images.push([id,sheets]);return id
 }
 write(gsub,gpos){
    const {em,advance,slug,glyphs}=this
    const glyf=new Bytes(),loca=new Bytes(),hmtx=new Bytes()
    let minX=0,minY=0,maxX=0,maxY=0,contours=0,minRight=0
    for(const g of glyphs){
        loca.u32(glyf.length)
        if(!g.rects.length){hmtx.words([g.advance,0]);continue}
        const {bounds,bytes,count}=writeShape(g.rects,this.scale,em)
        const [l,b,r,t]=bounds
        minX=Math.min(minX,l);minY=Math.min(minY,b);maxX=Math.max(maxX,r);maxY=Math.max(maxY,t)
        minRight=Math.min(minRight,g.advance-r);contours=Math.max(contours,count)
        hmtx.words([g.advance,l]);glyf.blob(bytes)
    }
    loca.u32(glyf.length)
    const head=new Bytes().u32(0x10000).u32(0x20000).u32(0).u32(0x5f0f3cf5)
    head.words([3,em])
    // Stable Mac epoch timestamps make identical builds byte-reproducible.
    for(let i=0;i<2;i++)head.u32(0).u32(3850070400)
    head.words([minX,minY,maxX,maxY,0,8,2,1,0])
    const hhea=new Bytes().u32(0x10000).words([em,0,0,advance,minX,minRight,maxX,1,0,0,0,0,0,0,0,glyphs.length])
    const maxp=new Bytes().u32(0x10000).words([glyphs.length,contours*4,contours,0,0,1,0,0,0,0,0,0,0,0])
    const post=new Bytes().u32(0x30000).zero(4).words([-60,46]).zero(20)
    const tables={
        glyf:glyf.finish(),loca:loca.finish(),hmtx:hmtx.finish(),head:head.finish(),
        hhea:hhea.finish(),maxp:maxp.finish(),post:post.finish(),cmap:charMap(this.chars),
        name:nameTable(this.title,slug,this.playhead),
        ...(this.playhead?variationTables(this.playhead,glyphs.length):{}), 'OS/2':os2(em,advance),
        ...(this.strike?{sbix:strike(this.strike,glyphs.length,this.h)}:paintTables([...this.palette.keys()],this.images)),
        GSUB:gsub,...(gpos?{GPOS:gpos}:{})
    }
    this.sizes=Object.fromEntries(Object.entries(tables).map(([k,v])=>[k,v.length]))
    return sfnt(tables)
 }
}

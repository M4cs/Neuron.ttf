// Re-run the original drawing programs. All input coordinates stay in 96 x 64
// world units, and high sample centers sit at (+/- 1/4, +/- 1/4) around each
// integer world center. No original color or mask raster enters this module.
import { W as worldWidth, H as worldHeight, K } from '../designstudy/ink.mjs'
import { setting } from '../designstudy/shores.mjs'
import { layout } from '../designstudy/layout.mjs'
import { character } from '../designstudy/figures.mjs'

export const W = worldWidth * 2, H = worldHeight * 2
export const center = x => x * 2 + 0.5
const first = x => Math.ceil(center(x))
const sample = i => (i - 0.5) / 2
export function mode(a,b,c,d) {
  // Majority, with ties resolved by first occurrence in row-major order.
  if (b===c && b===d) return b
  if (a===b || a===c || a===d) return a
  if (b===c || b===d) return b
  return c===d ? c : a
}

export function plane() {
  const pixels = Buffer.alloc(W*H), seg = Buffer.alloc(W*H), anchors = {}
  const point = (label,x,y) => anchors[label] = [Math.round(x), Math.round(y)]
  function brush(mask,dx=0,dy=0) {
    // Integer raster bounds are half open, rectangular brush bounds in
    // original coordinates are inclusive of both endpoint cells.
    function span(c,j,a,b) {
      if (j<0 || j>=H || a>=W || b<=0 || a>=b) return
      const lo=j*W+Math.max(a,0), hi=j*W+Math.min(b,W)
      if (hi-lo>11) { pixels.fill(c,lo,hi); seg.fill(mask,lo,hi) }
      else for (let i=lo; i<hi; ++i) { pixels[i]=c; seg[i]=mask }
    }
    function r(c,x0,y0,x1,y1) {
      const a=first(x0+dx-.5), b=first(x1+dx+.5)
      const j0=Math.max(0,first(y0+dy-.5)), j1=Math.min(H,first(y1+dy+.5))
      for (let j=j0; j<j1; ++j) span(c,j,a,b)
    }
    const d=(c,x,y)=>r(c,x,y,x,y)
    function e(c,x,y,rx,ry=rx) {
      x+=dx; y+=dy
      const j0=Math.max(0,first(y-ry)), j1=Math.min(H-1,Math.floor(center(y+ry)))
      for (let j=j0; j<=j1; ++j) {
        const reach=rx*Math.sqrt(Math.max(0,1-((sample(j)-y)/ry)**2))
        span(c,j,first(x-reach),Math.floor(center(x+reach))+1)
      }
    }
    function l(c,w,...xy) {
      // A one-unit hairline is exactly two samples across on its minor
      // axis. Broader paths sweep the original square nib along the line.
      // The native brush biases even widths by half a world unit.
      const offset=(w-1)/2 - ((w-1)>>1), pad=(w-1)/2, half=w/2
      for (let k=2; k<xy.length; k+=2) {
        const x0=xy[k-2]+dx+offset, y0=xy[k-1]+dy+offset
        const x1=xy[k]+dx+offset, y1=xy[k+1]+dy+offset
        const tall=Math.abs(y1-y0)>=Math.abs(x1-x0)
        let a=tall?y0:x0, b=tall?y1:x1, u=tall?x0:y0, v=tall?x1:y1
        if (a>b) { [a,b]=[b,a]; [u,v]=[v,u] }
        const slope=a===b?0:(v-u)/(b-a)
        const j0=Math.max(0,first(a-half)), j1=Math.min(tall?H:W,first(b+half))
        for (let j=j0; j<j1; ++j) {
          const t=sample(j)
          const p=u+slope*(Math.max(a,Math.min(b,t-pad))-a)
          const q=u+slope*(Math.max(a,Math.min(b,t+pad))-a)
          const lo=first(Math.min(p,q)-half), hi=first(Math.max(p,q)+half)
          if (tall) span(c,j,lo,hi)
          else for (let i=Math.max(0,lo); i<Math.min(H,hi); ++i) {
            pixels[i*W+j]=c; seg[i*W+j]=mask
          }
        }
      }
    }
    function p(c,...v) {
      let lo=Infinity, hi=-Infinity
      for (let k=1; k<v.length; k+=2) { lo=Math.min(lo,v[k]); hi=Math.max(hi,v[k]) }
      const j0=Math.max(0,first(lo+dy)), j1=Math.min(H,first(hi+dy))
      for (let j=j0; j<j1; ++j) {
        const y=sample(j)-dy, hits=[]
        for (let i=0; i<v.length; i+=2) {
          const h=(i+2)%v.length, y0=v[i+1], y1=v[h+1]
          if ((y0<=y)!==(y1<=y)) hits.push(dx+v[i]+(y-y0)*(v[h]-v[i])/(y1-y0))
        }
        hits.sort((a,b)=>a-b)
        for (let i=0; i<hits.length-1; i+=2) span(c,j,first(hits[i]),Math.floor(center(hits[i+1]))+1)
      }
      l(c,1,...v,v[0],v[1])
    }
    function sparkle(c,x,y,s=1) { r(c,x-s,y,x+s,y); r(c,x,y-s,x,y+s) }
    function stroke(c,w,...xy) { l(K,w+2,...xy); l(c,w,...xy) }
    function oval(c,x,y,u,v=u) { e(K,x,y,u+1,v+1); e(c,x,y,u,v) }
    function fill(c,...xy) { l(K,3,...xy,xy[0],xy[1]); p(c,...xy) }
    const mark=(name,x,y)=>point(name,x+dx,y+dy)
    return {d,r,e,l,p,sparkle,stroke,oval,fill,mark,dx,dy}
  }
  function reflect() {
    for (let y=0; y<H; ++y) {
      pixels.subarray(y*W,(y+1)*W).reverse()
      seg.subarray(y*W,(y+1)*W).reverse()
    }
    for (const pair of Object.values(anchors)) pair[0]=worldWidth-1-pair[0]
  }
  return {pixels,seg,anchors,brush,point,reflect,
    // shores.reflections() reads a shade in world coordinates for each
    // glint. Use the local mode of the already drawn high-resolution sky.
    get img() {
      const sky=Buffer.alloc(worldHeight*worldWidth)
      for (let y=0; y<worldHeight; ++y) for (let x=0; x<worldWidth; ++x) {
        const k=2*(W*y+x)
        sky[y*worldWidth+x]=mode(pixels[k],pixels[k+1],pixels[k+W],pixels[k+W+1])
      }
      return sky
    }
  }
}
export function draw(row) {
  const b=layout(row), surface=plane()
  const geo=setting(surface,b,b)
  character(surface,b)
  if (b.facing==='right') surface.reflect()
  return {img:surface.pixels, mask:surface.seg, anchors:surface.anchors, ...geo}
}

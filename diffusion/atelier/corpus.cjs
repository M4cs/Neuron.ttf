// Convert the artist's sheets into continuous training observations.
// No image files are emitted. Bounds, scale and pixel-center convention are
// recorded so the same registration is available to both learning tasks.
const fs = require('node:fs')
const {PNG} = require('pngjs')
const {createHash} = require('node:crypto')
process.chdir(__dirname)
const sheets = [
  ['cast.png','toad fox robot cat'],
  ['cast2.png','rabbit panda dog turtle'],
  ['cast3.png','cow mouse bear tiger'],
  ['cast4.png','bird dragon monkey pig']
]
const tests = new Set(['toad','panda','bear','pig'])
const N=84, poses=['standing','seated','working']
function observe(img,actor,pose,col,row,sheet) {
  const {width:W,height:H,data}=img
  const ax=Math.round(col*W/4), bx=Math.round((col+1)*W/4)
  // Use alpha valleys around the nominal division. Short sprites can
  // otherwise inherit an ear from the row below.
  function valley(k) {
    if(k===0) return 0
    if(k===3) return H
    const center=Math.round(k*H/3), delta=Math.round(H*.052)
    let best=center,min=Infinity
    for(let j=center-delta;j<=center+delta;j++){
      let ink=Math.abs(center-j)*.00001
      for(let y=j-4;y<=j+4;y++) for(let x=ax;x<bx;x++) ink+=+(data[(y*W+x)*4+3]>=126)
      if(ink<min){min=ink;best=j}
    }
    return best
  }
  const ay=valley(row), by=valley(row+1)
  let x0=W,y0=H,x1=0,y1=0
  for(let y=ay;y<by;y++) for(let x=ax;x<bx;x++) if(data[(y*W+x)*4+3]>=128){
    x0=Math.min(x0,x); x1=Math.max(x+1,x1)
    y0=Math.min(y0,y); y1=Math.max(y+1,y1)
  }
  if(x1<=x0||y1<=y0||x0===ax||x1===bx||y0===ay||y1===by)
    throw Error('Check separation of '+actor+' '+pose+' '+[x0,x1,ax,bx,y0,y1,ay,by])
  const scale=(N-3)/Math.max(x1-x0,y1-y0)
  const left=(N-(x1+x0)*scale)/2, top=(N-(y1+y0)*scale)/2
  const pixels=Buffer.alloc(N*N*4)
  for(let j=0;j<N;j++) for(let i=0;i<N;i++){
    const u=(i-left)/scale, v=(j-top)/scale
    const r=(1+i-left)/scale, b=(1+j-top)/scale
    const p=(j*N+i)*4, acc=[0,0,0,0]
    for(let y=Math.max(ay,Math.floor(v));y<Math.min(by,b);y++)
     for(let x=Math.max(ax,Math.floor(u));x<Math.min(bx,r);x++){
        const index=(y*W+x)*4
        const weight=(Math.min(r,x+1)-Math.max(u,x))*(Math.min(b,y+1)-Math.max(v,y))*data[index+3]
        for(let c=0;c<3;c++)acc[c]+=data[index+c]*weight
        acc[3]+=weight
     }
    if(acc[3]>0)for(let c=0;c<3;c++)pixels[p+c]=Math.round(acc[c]/acc[3])
    pixels[p+3]=Math.max(0,Math.min(255,Math.round(acc[3]*scale*scale)))
  }
  return {name:actor+'-'+pose,actor,pose,sheet,split:tests.has(actor)?'test':'train',
    bounds:[x0,y0,x1,y1],size:N,scale,left,top,rgba:pixels.toString('base64')}
}
const result=[],hashes={}
for (const [name,order] of sheets){
  if(!fs.existsSync(name)&&process.argv.includes('--partial'))continue
  const raw=fs.readFileSync(name)
  const img=PNG.sync.read(raw)
  hashes[name]=createHash('sha256').update(raw).digest('hex')
  if(img.colorType!==6)throw Error(name+' requires a transparent background')
  for(const [col,actor] of order.split(' ').entries())for(const [row,pose] of poses.entries()){
    result.push(observe(img,actor,pose,col,row,name))
  }
  console.log(name,img.width,img.height,order)
}
fs.writeFileSync('observations.json',JSON.stringify(result)+'\n')
fs.writeFileSync('sheets.json',JSON.stringify(hashes,null,2)+'\n')
console.log('Training observations',result.filter(i=>i.split==='train').length,'test',result.filter(i=>i.split==='test').length)

// Independent inference. This module consumes model bytes and public controls.
// It has no file access, scene generator, target-annotation or Python dependency.
const actors=['robot','fox','toad']
const actions=['fishing','flying','reading','playing guitar']
const gestures=['resting','leaning','reaching','raised']
const common=['hip','neck','eye','farGrip','nearGrip','farFoot','nearFoot']
const equipment=[['rodTip','float'],['farWingRoot','wingRoot'],['bookSpine'],['peg','soundhole']]
const cap=x=>Math.max(-127,Math.min(127,x))
const shift=(v,q)=>(v+(1<<(q-1)))>>q

function envelope(binary,flip,bands,features){
 if(binary.length!==96*64)throw Error('Expected one 96 by 64 binary actor mask')
 const rowMin=new Int16Array(64).fill(96),rowMax=new Int16Array(64).fill(-1)
 const colMin=new Int16Array(96).fill(64),colMax=new Int16Array(96).fill(-1)
 let x0=96,x1=-1,y0=64,y1=-1
 for(let i=0;i<binary.length;i++){
   if(binary[i]===0)continue
   if(binary[i]!==1)throw Error('Mask input is binary')
   const x=flip?95-i%96:i%96,y=i/96|0
   x0=Math.min(x0,x);x1=Math.max(x1,x)
   y0=Math.min(y0,y);y1=Math.max(y1,y)
   rowMin[y]=Math.min(rowMin[y],x);rowMax[y]=Math.max(rowMax[y],x)
   colMin[x]=Math.min(colMin[x],y);colMax[x]=Math.max(colMax[x],y)
 }
 if(x1<0||y1<0)throw Error('Actor is empty')
 const width=x1-x0+1,height=y1-y0+1
 features.push(cap(4*(width-40)),cap(4*(height-40)))
 function hull(start,n,center,lo,hi){
  for(let i=0;i<bands;i++){
   let a=96,b=-1
   const u=start+Math.floor(i*n/bands),v=start+Math.floor((i+1)*n/bands)
   for(let j=u;j<v;j++){
    if(hi[j]>=0){a=Math.min(a,lo[j]);b=Math.max(b,hi[j])}
   }
   if(b<0)features.push(0,0)
   else features.push(cap(2*(2*a-center)),cap(2*(2*b-center)))
  }
 }
 hull(y0,height,x0+x1,rowMin,rowMax)
 hull(x0,width,y0+y1,colMin,colMax)
 return [x0+x1,y0+y1]
}

export function poseModel(bytes){
 const view=new DataView(bytes.buffer,bytes.byteOffset,bytes.byteLength)
 if(view.getUint32(0,false)!==0x50385631)throw Error('P8V1 model required')
 const [d,h,k,n,unit,qx,bands,flags]=bytes.subarray(4,12)
 if(k!==18||n!==4||unit!==16||qx!==64||flags!==0||d!==(bands?13+4*bands:11))throw Error('Unrecognized pose layout')
 let cursor=12
 function integers(n,step){
   const out=new Int32Array(n)
   for(let i=0;i<n;i++,cursor+=step){
    out[i]=step===1?view.getInt8(cursor):step===2?view.getInt16(cursor,true):view.getInt32(cursor,true)
   }
   return out
 }
 const offset=integers(n*k,2),w=integers(d*h,1),bias=integers(h,4),sh=integers(h,1)
 const v=integers(h*k,1),c=integers(k,4),sy=integers(k,1)
 if(cursor!==bytes.length||[...sh,...sy].some(q=>q<1||q>24))throw Error('Malformed model')
 function predict({actor,action,gesture,facing},binary){
   const ai=actions.indexOf(action),flip=facing==='right'
   if(!actors.includes(actor)||ai<0||!gestures.includes(gesture)||!(flip||facing==='left'))throw Error('Unsupported controls')
   const x=[...actors.map(a=>a===actor?qx:0),...actions.map(a=>a===action?qx:0),...gestures.map(g=>g===gesture?qx:0)]
   const center=bands?envelope(binary,flip,bands,x):[95,63]
   const activation=new Int32Array(h)
   for(let j=0;j<h;j++){
     let z=bias[j]
     for(let i=0;i<d;i++)z+=x[i]*w[i*h+j]
     activation[j]=Math.min(127,Math.max(0,shift(z,sh[j])))
   }
   const names=common.concat(equipment[ai]),result={}
   for(let j=0;j<names.length*2;j++){
     let z=c[j]
     for(let i=0;i<h;i++)z+=activation[i]*v[i*k+j]
     const value=offset[ai*k+j]+shift(z,sy[j])+center[j%2]*(unit>>1)
     const label=names[j>>1]
     if(j%2)result[label].push(value/unit)
     else result[label]=[(flip?95*unit-value:value)/unit]
   }
   return result
 }
 return {predict,needsMask:bands!==0,features:d,hidden:h,unit}
}

import readline from 'node:readline'
import {once} from 'node:events'
import {draw} from './render.mjs'
import {rig} from './rig.mjs'
const input=readline.createInterface({input:process.stdin,crlfDelay:Infinity})
for await(const line of input){
 let frame
 try{
  const payload=JSON.parse(line)
  if(payload.anchorsOnly)frame=Buffer.from(JSON.stringify({anchors:rig(payload).anchors})+'\n')
  else {
   const out=draw(payload)
   frame=Buffer.concat([Buffer.from(JSON.stringify({anchors:out.anchors})+'\n'),out.idx,out.parts])
  }
 }catch(e){frame=Buffer.from(JSON.stringify({error:String(e.stack||e)})+'\n')}
 if(!process.stdout.write(frame))await once(process.stdout,'drain')
}

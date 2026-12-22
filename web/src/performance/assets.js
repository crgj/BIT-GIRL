import {MeshoptDecoder} from 'meshoptimizer'
const pending=new Map()
// Script payloads work from a local folder as well as http, without file: fetch privileges.
export function readAsset(id){
 if(pending.has(id))return pending.get(id).promise
 let resolve,reject
 const promise=new Promise((yes,no)=>{resolve=yes;reject=no})
 const script=document.createElement('script')
 pending.set(id,{resolve,reject,promise,script})
 script.src='assets/v4/'+id+'.js'
 script.onerror=()=>{pending.delete(id);script.remove();reject(Error('无法读取 '+script.src))}
 document.head.append(script)
 return promise
}
if(typeof window!=='undefined')window.BL01Asset=async(id,meta,pieces)=>{
 const entry=pending.get(id)
 try{
   const chunks=pieces.map(s=>Uint8Array.fromBase64?Uint8Array.fromBase64(s):Uint8Array.from(atob(s),c=>c.charCodeAt(0)))
   const stream=new Blob(chunks).stream().pipeThrough(new DecompressionStream('gzip'))
   const bytes=new Uint8Array(await new Response(stream).arrayBuffer())
   entry.resolve([meta,bytes])
 }catch(e){entry.reject(e)}
 finally{entry.script.remove();pending.delete(id)}
}
export function readTake(meta,bytes){
 let i=0
 const part=n=>{const r=bytes.subarray(i,i+n);i+=n;return r}
 const [poses,lenses,lights]=meta.tracks.map(n=>{const b=part(n);return new Float32Array(b.buffer,b.byteOffset,n/4)})
 const images=meta.images.map(part)
 if(i!==bytes.length)throw Error('动作包不完整')
 return {poses,lenses,lights,images}
}
export async function decodeModel(meta,bytes){
 await MeshoptDecoder.ready
 let i=0
 const meshes=[]
 for(const m of meta.meshes){
   let s=0
   const chunk=()=>{const b=i;i+=m.sizes[s++];return bytes.subarray(b,i)}
   function attr(Type,width){
      const a=new Type(m.n*width)
      MeshoptDecoder.decodeVertexBuffer(new Uint8Array(a.buffer),m.n,width*Type.BYTES_PER_ELEMENT,chunk())
      return a
   }
   const xyz=attr(Uint16Array,4),normal=attr(Uint8Array,4),skin=attr(Uint8Array,4)
   const weight=attr(Uint16Array,4),fx=attr(Uint8Array,4)
   const uv=m.uv?attr(Uint16Array,2):null
   const dynamic=m.dynamic?attr(Uint16Array,4):null
   const profile=m.profile?new Float32Array(Uint8Array.from(chunk()).buffer):null
   const index=new Uint32Array(m.indices)
   MeshoptDecoder.decodeIndexBuffer(new Uint8Array(index.buffer),m.indices,4,chunk())
   meshes.push({n:m.n,xyz,normal,skin,weight,fx,uv,dynamic,profile,index,groups:m.groups})
   if(m.n>150000&&typeof window!=='undefined')await new Promise(r=>setTimeout(r,0))
 }
 if(i!==bytes.length)throw Error('网格包不完整')
 return meshes
}

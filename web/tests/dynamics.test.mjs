import {FibreMotion} from '../src/performance/dynamics.js'
import {BufferAttribute,Vector3} from 'three'
import test from 'node:test'
import assert from 'node:assert/strict'
import fs from 'node:fs'
import {gunzipSync} from 'node:zlib'
import {decodeModel} from '../src/performance/assets.js'
const spec=JSON.parse(fs.readFileSync('assets/v4/scene.json'))
function unpack(key){
 const text=fs.readFileSync('assets/v4/'+key+'.js','utf8')
 const [,meta,pieces]=JSON.parse('['+text.slice(text.indexOf('(')+1,-1)+']')
 return decodeModel(meta,gunzipSync(Buffer.from(pieces.join(''),'base64')))
}
for(const key of ['motion','detail'])test(key+' carries continuous flow paths and all seated filaments',async()=>{
 const data=await unpack(key)
 let counts=[0,0],fibres=0
 for(const [i,m] of spec.meshes.entries()){
   const {dynamic,n,profile}=data[i]
   const tube=m.name.match(/(管壁|蓝芯)$/)
   if(tube){
      counts[tube[1]==='蓝芯'?1:0]++
      assert.equal(dynamic?.length,n*4,m.name)
      let lo=1,hi=0
      for(let j=0;j<n;j++){const s=dynamic[4*j]/65535;lo=Math.min(lo,s);hi=Math.max(hi,s)}
      assert.ok(hi-lo>.05&&hi-lo<.55,m.name)
   }
   if(!m.name.includes('透光单丝'))continue
   const count=profile.length/4
   assert.equal(count,3272)
   const seen=new Uint8Array(count)
   for(let j=0;j<n;j++){
      const id=dynamic[4*j],u=dynamic[4*j+1]
      assert.ok(id<count)
      seen[id]|=u===0?1:u===65535?2:u>26000&&u<40000?4:0
   }
   for(const v of seen)assert.equal(v,7)
   const model=new FibreMotion(profile),attr=new BufferAttribute(dynamic,4,true)
   const rig={real:new Float32Array(192)}
   model.advance(rig,1.33,1)
   const moved=new Set(),v=new Vector3()
   for(let j=0;j<n;j++){
      const t=attr.getY(j)
      const d=model.displace(v.set(0,0,0),attr,j).length()
      if(t===0||t===1)assert.equal(d,0)
      if(d>.00001)moved.add(dynamic[4*j])
   }
   assert.equal(moved.size,count)
   model.advance(rig,1.40,0)
   assert(model.values.every(x=>x===0))
   fibres+=count
 }
 assert.deepEqual(counts,[22,22]);assert.equal(fibres,3272)
})

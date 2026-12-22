import {Quaternion} from 'three'
import {blendSkin} from '../src/performance/snapshot.js'
import fs from 'node:fs'
import z from 'node:zlib'
import assert from 'node:assert/strict'
import {PosePlayer} from '../src/performance/rig.js'
import {decodeModel,readTake} from '../src/performance/assets.js'
const cache=fs.existsSync('../BL01_Rig/cache/v4-web/witness.json')?'../BL01_Rig/cache/v4-web':'checks/v4/samples'
const scene=JSON.parse(fs.readFileSync('assets/v4/scene.json'))
function payload(key){
 const s=fs.readFileSync('assets/v4/'+key+'.js','utf8')
 const [,meta,chunks]=JSON.parse('['+s.slice(s.indexOf('(')+1,-1)+']')
 const raw=z.gunzipSync(Buffer.from(chunks.join(''),'base64'))
 return [meta,new Uint8Array(raw)]
}
const take=readTake(...payload('take'))
const rig=new PosePlayer(scene,take)
const data=await decodeModel(...payload('detail'))
const test=JSON.parse(fs.readFileSync(cache+'/witness.json'))
const maps=data.map((_,i)=>new Map(JSON.parse(fs.readFileSync(cache+'/'+i+'.map'))))
const batches=[]
const report={frames:[],triangles:0,vertices:0}
for(const [i,d] of data.entries()){
 const m=scene.meshes[i]
 assert.equal(d.index.length,3*m.triangles)
 report.triangles+=m.triangles;report.vertices+=m.vertices
 assert.ok(d.n>=m.vertices-5)
 for(const t of d.index)if(t>=d.n)throw Error('Index out of bounds')
}
for(const [frame,items] of Object.entries(test)){
 rig.at(+frame-1)
 assert.equal(Object.keys(items).length,scene.meshes.length)
 for(const [k,mesh] of scene.meshes.entries()){
    const step=Math.max(1,Math.floor(mesh.vertices/37))
    const ids=Array.from({length:Math.ceil(mesh.vertices/step)},(_,j)=>j*step)
    assert.deepEqual(items[k].map(p=>p[0]),ids,mesh.name)
    assert.equal(maps[k].size,ids.length)
 }
 const errors=[]
 const batch={frame,real:Array.from(rig.real),dual:Array.from(rig.dual),ref:[]}
 if(!batches.length)batch.samples={xyz:[],skin:[],weight:[]}
 batches.push(batch)
 let worst=['',0]
 for(const [obj,positions] of Object.entries(items))for(const [orig,...ref] of positions){
    const v=maps[obj].get(orig)
    const d=data[obj]
    assert.ok(Number.isInteger(v)&&v>=0&&v<d.n,'Missing sample '+obj+':'+orig)
    if(batch.samples)for(const key of Object.keys(batch.samples))batch.samples[key].push(...d[key].subarray(v*4,v*4+4))
    batch.ref.push(...ref)
    const q=new Quaternion(),dual=new Quaternion()
    blendSkin(rig,d.skin,d.weight,v,q,dual)
    const [a,b,c,h]=q.toArray(),[e,f,g,j]=dual.toArray()
    const [x,y,z]=[0,1,2].map(k=>(d.xyz[4*v+k]/65535-.5)*1.28+(k===2?.56:0))
    const l=2*(b*z-c*y),m=2*(c*x-a*z),p=2*(a*y-b*x)
    const pos=[x+h*l+b*p-c*m+2*(h*e-j*a+b*g-c*f),
               y+h*m+c*l-a*p+2*(h*f-j*b+c*e-a*g),
               z+h*p+a*m-b*l+2*(h*g-j*c+a*f-b*e)]
    const err=1000*Math.hypot(...pos.map((x,k)=>x-ref[k]))
    errors.push(err)
    if(err>worst[1])worst=[scene.meshes[obj].name,err]
 }
 errors.sort((a,b)=>a-b)
 let result={frame,count:errors.length,median:errors[errors.length>>1],p99:errors[Math.floor(errors.length*.99)],max:errors.at(-1),object:worst[0]}
 console.log(result);report.frames.push(result)
}
fs.mkdirSync('checks/v4',{recursive:true})
if(process.argv.includes('--gpu')){
 const {checkSkin}=await import('./check-skin.mjs')
 const gpu=await checkSkin(batches)
 fs.writeFileSync('checks/v4/webgl.json',JSON.stringify(gpu,null,2))
 console.log(gpu.gpu,'maximum WebGL deviation (mm)',Math.max(...gpu.frames.map(x=>x.max)))
 assert(gpu.frames.every(f=>f.count===3268&&f.max<.04))
}
fs.writeFileSync('checks/v4/geometry.json',JSON.stringify(report,null,2))
assert(report.frames.length===9&&report.frames.every(f=>f.count===3268&&f.max<.04))
console.log(report.vertices,'source vertices',report.triangles,'triangles')

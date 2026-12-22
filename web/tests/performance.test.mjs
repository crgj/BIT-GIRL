import {test} from 'node:test'
import assert from 'node:assert/strict'
import fs from 'node:fs'
const read=path=>JSON.parse(fs.readFileSync(new URL('../assets/v4/'+path,import.meta.url),'utf8').replace(/^\uFEFF/,''))
test('published performance retains the BL-01 V4 scene and five original camera cuts',()=>{
 const s=read('scene.json')
 assert.equal(s.meshes.length,86)
 assert.equal(s.meshes.reduce((n,m)=>n+m.vertices,0),4624448)
 assert.equal(new Set(s.meshes.flatMap(m=>m.materials)).size,19)
 assert.equal(s.bones.length,48)
 assert.deepEqual([s.frames,s.fps],[288,24])
 assert.deepEqual(s.cuts.map(c=>c.frame),[1,53,113,155,215])
 assert.ok(s.meshes.some(m=>m.name.startsWith('Ferrules')))
 assert.ok(s.meshes.some(m=>m.name.startsWith('胸腹')))
 assert.equal(s.bones.filter(b=>/^(ring|index|middle|little|thumb)\./.test(b.name)).length,30)
})
test('three influences remain in the same hemisphere as the first bone',async()=>{
 const {blendSkin}=await import('../src/performance/snapshot.js')
 const {Quaternion}=await import('three')
 // With a running reference the final influence would flip incorrectly.
 const t=Math.sqrt(.99)
 const rig={real:[0,0,0,1, 0,t,0,.1, 0,-t,0,.1],dual:Array(12).fill(0)}
 const q=new Quaternion(),d=new Quaternion()
 blendSkin(rig,[0,1,2,0],[.4,.3,.3,0],0,q,d)
 assert.ok(q.angleTo(new Quaternion())<1e-6)
 rig.real.splice(4,4,0,-t,0,-.1)
 blendSkin(rig,[0,1,2,0],[.4,.3,.3,0],0,q,d)
 assert.ok(q.angleTo(new Quaternion())<1e-6)
})

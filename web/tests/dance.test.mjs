import {test} from 'node:test'
import assert from 'node:assert/strict'
import {repertoire,poseAt} from '../src/dance.js'
import {PosePlayer} from '../src/performance/rig.js'
import fs from 'node:fs'
const data=JSON.parse(fs.readFileSync('assets/v4/scene.json'))
test('all dance phrases are distinct, cyclic, and drive both arms, wrists and torso',()=>{
 const rig=new PosePlayer(data,{})
 assert.equal(new Set(repertoire.map(d=>d.name)).size,36)
 const keys=new Set()
 for(const d of repertoire){
   const sample=t=>poseAt(rig,d,t)
   const a=sample(0),b=sample(d.seconds)
   const sig=[]
   for(const name of ['head','thorax','upper_arm.L','upper_arm.R','forearm.R','forearm.L','hand.R','hand.L']){
     const q=a.get(name)
     assert(q.angleTo(b.get(name))<1e-5,d.name+' loop '+name)
     let extent=0
     for(let j=0;j<16;j++){
        const p=sample(j*d.seconds/16).get(name)
        assert.ok(Math.abs(1-p.length())<1e-5)
        extent=Math.max(extent,p.angleTo(q))
        if(name.startsWith('upper_arm'))sig.push(...p.toArray().map(x=>x.toFixed(2)))
     }
     assert.ok(extent>.031,d.name+' '+name)
   }
   keys.add(sig.join())
 }
 assert.equal(keys.size,36)
})

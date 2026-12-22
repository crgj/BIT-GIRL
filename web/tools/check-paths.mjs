import fs from 'node:fs'
import {Vector3} from 'three'
import {repertoire,poseAt} from '../src/dance.js'
import {PosePlayer} from '../src/performance/rig.js'
import {state,toolPath} from '../src/motion.js'
const scene=JSON.parse(fs.readFileSync('assets/v4/scene.json'))
const rig=new PosePlayer({...scene,lights:[]},{})
const get=(name,x=0,y=0,z=0)=>new Vector3(x,y,z).applyMatrix4(rig.skeleton.getBoneByName(name).matrixWorld)
const links=toolPath({...state(),retreat:300,orbit:125}).map(v=>new Vector3(...v))
const toRoom=v=>new Vector3(v.x,v.z,-v.y).multiplyScalar(1000).applyAxisAngle(new Vector3(0,1,0),22*Math.PI/180).add(new Vector3(0,1070,0))
const steps=256
const report=[]
for(const dance of repertoire){
 let minHead=1,minChest=1,dist=1,height=0,clearance=2000
 for(let i=0;i<steps;i++){
   rig.edits=poseAt(rig,dance,dance.seconds*i/steps)
   rig.at(0,true)
   const head=get('head',0,.094,.013)
   const chest=get('thorax',0,.071,.038)
   const hands=['R','L'].map(s=>[get('hand.'+s),...['thumb','little','ring','middle','index'].flatMap(f=>[get(f+'.01.'+s),get(f+'.02.'+s),get(f+'.03.'+s),get(f+'.03.'+s,0,.021)])])
   for(const v of hands.flat()){
      minHead=Math.min(minHead,v.distanceTo(head))
      minChest=Math.min(minChest,v.distanceTo(chest))
      height=Math.max(height,v.z)
      const room=toRoom(v)
      for(let k=1;k<links.length;k++){
         const a=links[k-1],q=links[k].clone().sub(a)
         const t=Math.min(1,Math.max(0,q.dot(room.clone().sub(a))/q.lengthSq()))
         clearance=Math.min(clearance,a.clone().addScaledVector(q,t).distanceTo(room))
      }
   }
   for(const a of hands[0])for(const b of hands[1])dist=Math.min(dist,a.distanceTo(b))
 }
 report.push({name:dance.name,minHead,minChest,dist,height,clearance})
}
fs.writeFileSync('checks/v4/paths.json',JSON.stringify({steps,report},null,2))
for(const k of ['minHead','minChest','dist','height','clearance']){
 const low=report.sort((a,b)=>(k==='height'?-1:1)*(a[k]-b[k]))
 console.log(k,low.slice(0,4).map(x=>x.name+':'+x[k].toFixed(3)).join(' '))
}
for(const x of report){
 if(x.dist<.055||x.minHead<.16||x.minChest<.16||x.clearance<180||x.height>1.39)
   throw Error('Check sampled clearance '+JSON.stringify(x))
}

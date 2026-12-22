import {poseAt} from '../dance.js'
import * as T from 'three'
import {Actor} from './actor.js'
import {bindSnapshot} from './snapshot.js'
import data from '../../assets/v4/scene.json' with {type:'json'}

const rad=Math.PI/180
const height=1070
const digits=data.bones.filter(b=>/^(little|index|ring|middle|thumb)\./.test(b.name))
const pitch=new T.Vector3(1,0,0),tilt=new T.Quaternion()

export function buildRobot(parent){
 const base=new T.Group()
 base.name='白翎 BL-01'
 base.rotation.y=22*rad
 parent.add(base)
 // Blender uses Z up in metres. B4 uses Y up in millimetres.
 const mount=new T.Group()
 mount.name='V4 · 骨骼绑定'
 mount.rotation.x=-Math.PI/2
 mount.scale.setScalar(1000)
 mount.position.y=height
 base.add(mount)
 const actor=new Actor(data,mount,true)
 const mat=new T.MeshBasicMaterial({visible:false}),point=new T.Vector3()
 const targets=[]
 function locator(name,bone,radius,offset=0){
   const mesh=new T.Mesh(new T.SphereGeometry(radius,12,8),mat)
   mesh.name=name;mesh.userData.pickOnly=true
   base.add(mesh);targets.push({mesh,bone,offset})
 }
 locator('面甲','head',108,.098)
 locator('白翎胸架','thorax',158,.05)
 locator('白翎腰架','pelvis',146)
 for(const s of ['R','L']){
   locator('灵巧手','hand.'+s,87,.087)
   locator('肘关节','forearm.'+s,56)
   locator('肩轴','upper_arm.'+s,67)
 }
 let detail
 async function setDetail(enabled){
    if(enabled&&!actor.levels.detail){
      detail??=actor.level('detail').then(buffers=>{
        actor.attach('detail',buffers)
        bindSnapshot(actor,actor.levels.detail)
      }).catch(e=>{detail=null;throw e})
      await detail
    }
    actor.setLevel(enabled?'detail':'motion')
    document.body.dataset.precision=actor.state
 }
 const ready=actor.open().then(()=>{
    bindSnapshot(actor,actor.levels.motion)
    document.body.dataset.rig='BL01-V4'
 }).catch(e=>{
    document.querySelector('#loading').textContent='机体载入失败，请检查 assets/v4 资源。'
    throw e
 })
 let lastDance=null,origin
 function update(s){
   const rig=actor.rig
   if(lastDance!==s.dance){
     origin=new Map(rig.edits)
     lastDance=s.dance
   }
   rig.edits.clear()
   rig.offset('neck',s.turn*.34)
   rig.offset('head',s.turn*.66)
   rig.edits.get('head').multiply(tilt.setFromAxisAngle(pitch,s.nod*rad))
   for(const side of ['R','L']){
     rig.offset('upper_arm.'+side,(side==='R'?1:-1)*s.spread)
     rig.offset('forearm.'+side,-s.elbow)
   }
   for(const {name} of digits)rig.offset(name,s.grasp*(name.startsWith('thumb')?.12:.26))
   if(s.dance?.ready){
     const d=s.dance,t=d.mix*d.mix*(3-2*d.mix)
     for(const [name,q] of poseAt(rig,d.track,d.time)){
        const start=origin.get(name)??rig.edits.get(name)??new T.Quaternion()
        rig.edits.set(name,q.slerp(start,1-t))
     }
   }else if(s.dance)origin=new Map(rig.edits)
   actor.pose(0,true)
   const u=actor.u
   actor.effects(s.t,s.liquidTime??s.t,s.sway*.01)
   u.workGrade.value=s.quality===false?0:.0105*s.light
   u.shellShift.value.set(0,-.00122*s.mask,0).applyQuaternion(tilt.fromArray(rig.real,4*rig.bones.indexOf(rig.skeleton.getBoneByName('head'))))
   for(const mesh of actor.levels[actor.state].children){
     if(mesh.userData.part!=='fibres')continue
     mesh.visible=s.layer<99.99
     mesh.position.y=-.0018*s.layer
   }
   for(const {mesh,bone,offset} of targets){
     point.set(0,offset,0).applyMatrix4(rig.skeleton.getBoneByName(bone).matrixWorld)
     if(bone==='head')point.add(u.shellShift.value)
     mesh.position.set(point.x*1000,height+point.z*1000,-point.y*1000)
   }
 }
 return {base,ready,update,setDetail,get full(){return actor.state==='detail'}}
}

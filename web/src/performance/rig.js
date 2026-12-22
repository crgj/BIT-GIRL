import {Bone,Matrix4,Quaternion,Vector3,Skeleton} from 'three'
const v=new Vector3(),r=new Quaternion(),w=new Quaternion(),m=new Matrix4(),t=new Quaternion()
function read(track,at,count,k,p,q){
 const a=7*(count*Math.floor(at)+k),b=Math.min(track.length-7,a+7*count)
 const f=at%1
 p.fromArray(track,a).lerp(v.fromArray(track,b),f)
 q.fromArray(track,a+3).slerp(r.fromArray(track,b+3),f)
}
export class PosePlayer {
 constructor(scene,take){
    this.scene=scene
    this.take=take
    this.bones=scene.bones.map(meta=>{const b=new Bone();b.name=meta.name;return b})
    this.bones.forEach((b,i)=>{
       const {parent,rest}=scene.bones[i]
       if(parent>=0)this.bones[parent].add(b)
       m.fromArray(rest)
       if(parent>=0)m.premultiply(new Matrix4().fromArray(scene.bones[parent].rest).invert())
       m.decompose(b.position,b.quaternion,b.scale)
    })
    this.skeleton=new Skeleton(this.bones,scene.bones.map(b=>new Matrix4().fromArray(b.rest).invert()))
    this.real=new Float32Array(this.bones.length*4)
    this.dual=new Float32Array(this.real.length)
    this.lightPositions=scene.lights.map(()=>new Vector3())
    this.rotations=scene.lights.map(()=>new Quaternion())
    this.edits=new Map()
 }
 at(frame,rest=false){
    const {poses,lights}=this.take
    const pos=Math.min(this.scene.frames-1,Math.max(0,frame))
    for(let i=0;i<this.bones.length;i++){
       const bone=this.bones[i]
       if(rest){
          const {parent,rest:matrix}=this.scene.bones[i]
          m.fromArray(matrix)
          if(parent>=0)m.premultiply(this.skeleton.boneInverses[parent])
          m.decompose(bone.position,bone.quaternion,bone.scale)
       }else read(poses,pos,this.bones.length,i,bone.position,bone.quaternion)
       let extra=this.edits.get(bone.name)
       if(extra)bone.quaternion.multiply(extra)
    }
    for(const b of this.bones)if(!b.parent)b.updateMatrixWorld(true)
    for(let i=0;i<this.bones.length;i++){
       m.multiplyMatrices(this.bones[i].matrixWorld,this.skeleton.boneInverses[i])
       w.setFromRotationMatrix(m).normalize().toArray(this.real,4*i)
       const a=m.elements
       t.set(.5*a[12],.5*a[13],.5*a[14],0).multiply(w).toArray(this.dual,4*i)
    }
    for(let i=0;i<this.lightPositions.length;i++)
       read(lights,pos,this.lightPositions.length,i,this.lightPositions[i],this.rotations[i])
    return this
 }
 offset(name,angle){
    const i=this.bones.findIndex(b=>b.name===name)
    if(i<0)return
    const a=new Vector3(0,0,1)
    if(name.startsWith('upper_arm'))a.set(0,1,0)
    if(name.startsWith('forearm.'))a.set(1,0,0)
    if(!/^(index|middle|ring|little|thumb)\./.test(name))a.transformDirection(this.skeleton.boneInverses[i])
    this.edits.set(name,new Quaternion().setFromAxisAngle(a,angle*Math.PI/180))
 }
 lens(frame,cam){
    const {frames,cuts}=this.scene
    const x=Math.min(frames-1,Math.max(0,frame))
    const a=Math.floor(x),b=Math.min(frames-1,a+1)
    const f=cuts.some(c=>c.frame===b+1)?0:x-a
    const clip=this.take.lenses
    cam.position.fromArray(clip,8*a).lerp(v.fromArray(clip,8*b),f)
    cam.quaternion.fromArray(clip,8*a+3).slerp(r.fromArray(clip,8*b+3),f)
    const hf=Math.tan(clip[8*a+7]*.5)
    cam.fov=Math.atan(hf*Math.max(1,.8/cam.aspect))*360/Math.PI
    cam.updateProjectionMatrix()
    cam.updateMatrixWorld()
 }
}

import * as T from 'three'

// The portable GLB represents the current rig at a single instant, in metres.
// Bake the same signed, normalized dual quaternions as the GPU vertex stage.
export function blendSkin({real,dual},joints,blends,i,q,d){
   let x=0,y=0,z=0,w=0,a=0,b=0,c=0,h=0
   const base=joints[4*i]*4
   for(let j=i*4;j<i*4+4;j++){
      if(!blends[j])continue
      const k=joints[j]*4
      const dot=real[base]*real[k]+real[base+1]*real[k+1]+real[base+2]*real[k+2]+real[base+3]*real[k+3]
      const f=blends[j]*(dot<0?-1:1)
      x+=f*real[k];y+=f*real[k+1];z+=f*real[k+2];w+=f*real[k+3]
      a+=f*dual[k];b+=f*dual[k+1];c+=f*dual[k+2];h+=f*dual[k+3]
   }
   const scale=1/Math.sqrt(x*x+y*y+z*z+w*w)
   q.set(x*scale,y*scale,z*scale,w*scale)
   d.set(a*scale,b*scale,c*scale,h*scale)
}
function bakeGeometry(source,rig,materials,shift,fibres){
 const {point,nAO,blends,joints,uv}=source.attributes
 const geo=new T.BufferGeometry()
 const position=new T.BufferAttribute(new Float32Array(3*point.count),3)
 const normal=new T.BufferAttribute(new Float32Array(3*point.count),3)
 const q=new T.Quaternion(),d=new T.Quaternion(),rot=new T.Quaternion(),v=new T.Vector3()
 for(let i=0;i<point.count;i++){
   blendSkin(rig,joints.array,blends.array,i,q,d)
   d.multiply(rot.copy(q).conjugate())
   v.fromBufferAttribute(point,i).subScalar(.5).multiplyScalar(1.28);v.z+=.56
   if(source.attributes.dynamics&&materials[0].defines.STRAND)fibres.displace(v,source.attributes.dynamics,i)
   v.applyQuaternion(q)
   position.setXYZ(i,v.x+2*d.x,v.y+2*d.y,v.z+2*d.z)
   v.fromBufferAttribute(nAO,i).multiplyScalar(2).subScalar(1).normalize().applyQuaternion(q)
   normal.setXYZ(i,v.x,v.y,v.z)
 }
 geo.setAttribute('position',position)
 geo.setAttribute('normal',normal)
 geo.setIndex(source.index)
 if(uv)geo.setAttribute('uv',uv)
 for(const g of source.groups){
   geo.addGroup(g.start,g.count,g.materialIndex)
   if(shift.lengthSq()&&parseInt(materials[g.materialIndex].name)===1){
     const moved=new Set(source.index.array.subarray(g.start,g.start+g.count))
     for(const i of moved){
       v.fromBufferAttribute(position,i).add(shift)
       position.setXYZ(i,v.x,v.y,v.z)
     }
   }
 }
 return geo
}
export function bindSnapshot(actor,group){
 const cache=new Map()
 function portable({name}){
    const id=parseInt(name)
    if(!cache.has(id)){
      const color=[3,4,5,6,17].includes(id)?0x262832:id===9?0x0e1e45:
        [8,10].includes(id)?0x087dff:id===16?0x556074:id>=11&&id<=13?0xfff8ee:0xd2d6e0
      const clear=[7,8,14].includes(id)
      cache.set(id,new T.MeshStandardMaterial({name,color,roughness:id===1?.21:.34,
         emissive:id===10?0x005bf5:0,transparent:clear,opacity:clear?.68:1,side:T.DoubleSide}))
    }
    return cache.get(id)
 }
 for(const mesh of group.children){
   mesh.raycast=()=>{}
   mesh.stationSnapshot=()=>new T.Mesh(
     bakeGeometry(mesh.geometry,actor.rig,mesh.material,actor.u.shellShift.value,actor.fibres),mesh.material.map(portable))
 }
}

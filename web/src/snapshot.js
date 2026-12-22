import {GLTFExporter} from 'three/addons/exporters/GLTFExporter.js'
import {Group,Mesh,MeshStandardMaterial,Source,Vector3} from 'three'

// Snapshot transform hierarchy, deforming buffers and active screen images at one tick.
// The interactive source is authoritative for animation. Distances in glTF are metres.
export async function glb(scene){
 const root=new Group()
 root.scale.setScalar(.001)
 root.name='B4-01 · 白翎 BL-01'
 const materials=new Map(),geometries=new Map()
 function staticGeometry(obj){
   const src=obj.geometry
   if(obj.userData.moving&&!obj.material.normalMap)return src.clone()
   if(!obj.material.normalMap)return src
   if(geometries.has(src))return geometries.get(src)
   const geo=src.clone()
   if(!geo.index)geo.setIndex(Array.from({length:geo.attributes.position.count},(_,i)=>i))
   geo.computeTangents()
   // A pole or a collapsed UV triangle needs a stable fallback frame.
   const {normal,tangent}=geo.attributes
   const t=new Vector3(),n=new Vector3()
   for(let i=0;i<tangent.count;i++){
     t.fromBufferAttribute(tangent,i)
     if(t.lengthSq()>.99)continue
     n.fromBufferAttribute(normal,i)
     if(n.lengthSq()<1e-9){n.set(0,0,1);normal.setXYZ(i,0,0,1)}
     if(Math.abs(n.y)<.94)t.set(0,1,0);else t.set(1,0,0)
     t.cross(n).normalize()
     tangent.setXYZW(i,t.x,t.y,t.z,1)
   }
   geometries.set(src,geo)
   return geo
 }
 let counter=0
 function snapshot(obj,parent){
   if(!obj.visible&&!obj.userData.wall)return
   if(obj.userData.pickOnly||obj.isLight||obj.isSprite||obj.isReflector||obj.material?.isShaderMaterial)return
   let dst
   if(obj.stationSnapshot)dst=obj.stationSnapshot()
   else if(obj.isMesh){
     const mat=obj.material
     let material=mat
     const intensity=Math.max(mat.color.r,mat.color.g,mat.color.b)
     if(materials.has(mat))material=materials.get(mat)
     else if(mat.isMeshBasicMaterial&&intensity>1){
       material=new MeshStandardMaterial({color:0,emissive:mat.color.clone().multiplyScalar(1/intensity),emissiveIntensity:intensity})
       material.name=mat.name||"workLight"
       materials.set(mat,material)
     }else if(mat.attenuationDistance<Infinity){
       material=mat.clone();material.attenuationDistance*=.001;materials.set(mat,material)
     }else if(mat.map?.isCanvasTexture&&mat.map.image.width===640){
       const image=document.createElement('canvas')
       image.width=640;image.height=350
       image.getContext('2d').drawImage(mat.map.image,0,0)
       material=mat.clone();material.map=mat.map.clone()
       material.map.source=new Source(image)
     }
     dst=new Mesh(staticGeometry(obj),material)
   }else if(obj.isGroup)dst=new Group()
   else return
   dst.name=obj.name||(obj.userData.wall?'围护 '+(++counter):'')
   dst.position.copy(obj.position);dst.quaternion.copy(obj.quaternion);dst.scale.copy(obj.scale)
   parent.add(dst)
   for(const child of obj.children)snapshot(child,dst)
   if(dst.isGroup&&!dst.children.length)parent.remove(dst)
 }
 for(const child of scene.children)snapshot(child,root)
 root.updateMatrixWorld(true)
 const data=await new GLTFExporter().parseAsync(root,{binary:true,onlyVisible:true})
 return new Blob([data],{type:'model/gltf-binary'})
}

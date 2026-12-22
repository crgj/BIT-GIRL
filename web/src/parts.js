import * as T from 'three'
import {RoundedBoxGeometry} from 'three/addons/geometries/RoundedBoxGeometry.js'
import {mergeGeometries} from 'three/addons/utils/BufferGeometryUtils.js'
export {T}
export const V=p=>p.isVector3?p.clone():new T.Vector3(...p)
export const pi=Math.PI, tau=pi*2
export function group(parent,x=0,y=0,z=0,name=''){
 const o=new T.Group();o.position.set(x,y,z);o.name=name;parent?.add(o);return o
}
export function mesh(g,geo,m,p=[0,0,0]){
 const o=new T.Mesh(geo,m);o.position.copy(V(p));g.add(o);o.castShadow=o.receiveShadow=!m.transparent&&!m.transmission&&!m.isMeshBasicMaterial;return o
}
const cache=new Map()
function cached(id,fn){if(!cache.has(id))cache.set(id,fn());return cache.get(id)}
export function box(g,m,p,d,r=0){
 const geometry=cached(d+'box'+r,()=>r?new RoundedBoxGeometry(...d,2,Math.min(r,...d.map(i=>i*.49))):new T.BoxGeometry(...d))
 return mesh(g,geometry,m,p)
}
export function ball(g,m,p,d,seg=20){
 const o=mesh(g,cached('ball'+seg,()=>new T.SphereGeometry(1,seg,Math.max(8,Math.floor(seg*.66)))),m,p)
 o.scale.set(...(Array.isArray(d)?d:[d,d,d]));return o
}
export function cyl(g,m,p,r,h,axis='y',r2=r,segments=28){
 const o=mesh(g,cached(['c',r,h,r2,segments].join(),()=>new T.CylinderGeometry(r2,r,h,segments)),m,p)
 if(axis==='z')o.rotation.x=pi/2
 if(axis==='x')o.rotation.z=-pi/2
 return o
}
export function ring(g,m,p,r,t,axis='z',arc=tau){
 const o=mesh(g,cached(['tor',r,t,arc].join(),()=>new T.TorusGeometry(r,t,10,r>300?144:40,arc)),m,p)
 if(axis==='y')o.rotation.x=-pi/2
 if(axis==='x')o.rotation.y=pi/2
 return o
}
export function place(o,a,b){
 const dir=V(b).sub(V(a));o.position.copy(V(a));o.quaternion.setFromUnitVectors(new T.Vector3(0,1,0),dir.normalize());return o
}
export function rod(g,m,a,b,r,r2=r,n=20){
 const h=V(b).distanceTo(V(a)),o=cyl(g,m,[0,0,0],r,h,'y',r2,n)
 return place(o,V(a).lerp(V(b),.5),b)
}
export function pipe(g,m,points,r,seg=8,n=0){
 const c=new T.CatmullRomCurve3(points.map(V))
 return mesh(g,new T.TubeGeometry(c,n||Math.max(10,(points.length-1)*6),r,seg,false),m)
}
export function tag(g,m,p,w,h,rot=[0,0,0]){
 const o=mesh(g,new T.PlaneGeometry(w,h),m,p)
 o.rotation.set(...rot,'YXZ');return o
}
export function bolt(g,m,p,r=4,axis='z'){
 cyl(g,m.dark,p,r*1.12,1.3,axis,r*1.12,12)
 cyl(g,m.alloy,p,r,2,axis,r,12)
 cyl(g,m.dark,p,r*.48,2.4,axis,r*.48,6)
}
// Flatten rigid draw calls without collapsing articulated children.
export function batch(g){
 const sets=new Map()
 for(const c of [...g.children]){
   if(!c.isMesh||c.userData.moving||c.material.transparent||c.isInstancedMesh)continue
   const rows=sets.get(c.material)||[];rows.push(c);sets.set(c.material,rows)
 }
 for(const [mat,rows] of sets){
   if(rows.length<2)continue
   const parts=rows.map(o=>{
     o.updateMatrix()
     const b=o.geometry.clone()
     if(!b.index)b.setIndex(Array.from({length:b.attributes.position.count},(_,i)=>i))
     if(!b.attributes.uv)b.setAttribute('uv',new T.BufferAttribute(new Float32Array(b.attributes.position.count*2),2))
     b.applyMatrix4(o.matrix);g.remove(o);return b
   })
   mesh(g,mergeGeometries(parts),mat)
   for(const p of parts)p.dispose()
 }
}
export function surface(g,m,n,k,fn){
 const pts=[],uv=[],idx=[]
 for(let j=0;j<=k;j++)for(let i=0;i<=n;i++){
   pts.push(...fn(i/n,j/k));uv.push(i/n,j/k)
   if(i<n&&j<k){const a=j*(n+1)+i,b=a+n+1;idx.push(a,b,a+1,a+1,b,b+1)}
 }
 const b=new T.BufferGeometry()
 b.setAttribute('position',new T.Float32BufferAttribute(pts,3));b.setAttribute('uv',new T.Float32BufferAttribute(uv,2))
 b.setIndex(idx);b.computeVertexNormals()
 return mesh(g,b,m)
}
export function stripe(g,m,p,w,h,rot=[0,0,0]){
 const f=group(g,...p);f.rotation.set(...rot,'YXZ')
 box(f,m.dark,[0,0,0],[w,h,6],3);box(f,m.ice,[0,0,3.2],[w*.77,h*.34,2],1)
 return f
}
export function canvasMap(w,h,paint){
 const c=document.createElement('canvas')
 c.width=w;c.height=h
 const ctx=c.getContext('2d');paint(ctx,w,h)
 const t=new T.CanvasTexture(c);t.colorSpace=T.SRGBColorSpace;t.anisotropy=4
 return t
}
export function contact(g,p,w,h,opacity=.6){
 const tex=cached('shadow',()=>canvasMap(128,128,c=>{
   const a=c.createRadialGradient(64,64,0,64,64,64)
   a.addColorStop(0,'#000');a.addColorStop(.48,'rgba(0,0,0,.62)');a.addColorStop(1,'rgba(0,0,0,0)');c.fillStyle=a;c.fillRect(0,0,128,128)
 }))
 return tag(g,new T.MeshBasicMaterial({map:tex,transparent:true,depthWrite:false,opacity}),p,w,h,[-pi/2,0,0])
}

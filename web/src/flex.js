import {T,V,mesh,tau,pipe,surface} from './parts.js'
// A gravity-oriented parabolic strand, solving its discrete arc length by bisection.
// Routed bundles on the chassis instead use a spline through moving guides.
export function solveSpan(a,b,length,n=20){
 const dx=b[0]-a[0],dy=b[1]-a[1],dz=b[2]-a[2],flat=Math.hypot(dx,dz)
 let lo=0,hi=length
 for(let j=0;j<19;j++){
  const h=(lo+hi)/2
  let d=0
  for(let i=0;i<n;i++)d+=Math.hypot(flat,dy-4*h*(1-(2*i+1)/n))/n
  if(d<length)lo=h;else hi=h
 }
 return Array.from({length:n+1},(_,i)=>{
   const t=i/n
   return [a[0]+dx*t,a[1]+dy*t-4*lo*t*(1-t),a[2]+dz*t]
 })
}
// Oscillate a Catmull-Rom carrier span by span. Zero displacement and zero
// slope at each guide; the original subspan shape remains when sway is off.
export function flexGuides(points,time,tension,sway,steps=6){
 const spline=new T.CatmullRomCurve3(points.map(V))
 const curve=spline.getPoints(steps*(points.length-1))
 const gain=(1-.008*tension)*sway*.00024
 for(let j=0;j<points.length-1;j++){
   const scale=gain*curve[j*steps].distanceTo(curve[(j+1)*steps])
   for(let i=1;i<steps;i++){
     const t=i/steps,k=i+j*steps,amp=scale*Math.sin(t*Math.PI)**2
     curve[k].x+=amp*.4*Math.sin(4.9*time+t*4+j)
     curve[k].z+=amp*Math.sin(6.1*time-3*t+1.9*j)
   }
 }
 return curve.map(v=>v.toArray())
}
export function cable(g,m,r,n=21,k=6){
 // A fixed topology, transported tangent frame. No geometry churn during motion.
 const geo=new T.BufferGeometry(),p=new T.BufferAttribute(new Float32Array((n+1)*k*3),3),norm=p.clone()
 const idx=[],uv=[],sn=[],cs=[]
 for(let j=0;j<k;j++){sn.push(Math.sin(tau*j/k));cs.push(Math.cos(tau*j/k))}
 for(let i=0;i<=n;i++)for(let j=0;j<k;j++){
   uv.push(i/n,j/k)
   const a=i*k+j,b=i*k+(j+1)%k
   if(i<n)idx.push(a,b,b+k,a,b+k,a+k)
 }
 geo.setAttribute('position',p);geo.setAttribute('normal',norm)
 geo.setAttribute('uv',new T.Float32BufferAttribute(uv,2));geo.setIndex(idx)
 const obj=mesh(g,geo,m)
 obj.frustumCulled=false;obj.userData.moving=true;obj.castShadow=false
 const t=new T.Vector3(),w=new T.Vector3(),z=new T.Vector3(),off=new T.Vector3()
 let last=''
 function update(points){
   const key=points.flat().map(v=>Math.round(v*100)).join(',')
   if(last===key)return
   last=key
   const nodes=new T.CatmullRomCurve3(points.map(V)).getPoints(n)
   w.set(0,0,1)
   for(let i=0;i<=n;i++){
     const center=nodes[i]
     t.subVectors(nodes[Math.min(n,i+1)],nodes[Math.max(0,i-1)]).normalize()
     if(Math.abs(t.dot(w))>.99)w.set(1,0,0)
     z.crossVectors(t,w).normalize();w.crossVectors(z,t).normalize()
     for(let j=0;j<k;j++){
       off.copy(w).multiplyScalar(cs[j]).addScaledVector(z,sn[j])
       norm.setXYZ(i*k+j,off.x,off.y,off.z)
       off.multiplyScalar(r).add(center);p.setXYZ(i*k+j,off.x,off.y,off.z)
     }
   }
   p.needsUpdate=norm.needsUpdate=true
 }
 update.obj=obj
 return update
}
export function band(g,m,nodes,width,axis=[0,1,0],count=10){
 const dir=V(axis).normalize(),ts=nodes.length-1
 // Pack fibers into a lenticular braid instead of a line of unrelated ropes.
 if(width>=12){
   const spline=new T.CatmullRomCurve3(nodes.map(V))
   const r=nodes.map(p=>p[3]??1)
   const frame=Array.from({length:ts*10+1},(_,i)=>{
      const u=i/(ts*10),v=u*ts,j=Math.min(ts-1,Math.floor(v))
      const tangent=spline.getTangent(u),n=V(dir).cross(tangent).normalize()
      if(n.z*Math.sign(nodes[1][2])<0)n.negate()
      const f=r[j]+(r[j+1]-r[j])*(v-j)
      return {p:spline.getPoint(u),n,d:width*f}
   })
   surface(g,m.yarn,ts*10,16,(u,v)=>{
     const {p,n,d}=frame[Math.round(u*ts*10)]
     const a=tau*v
     return V(p).addScaledVector(dir,d*.525*Math.cos(a)).addScaledVector(n,d*(.174+.171*Math.sin(a))).toArray()
   })
 }
 for(let i=0;i<count;i++){
   const t=(i+.5)/count-.5
   const path=nodes.map(([x,y,z,f=1],j)=>{
    const u=j/ts
    const p=V([x,y,z]).addScaledVector(dir,width*f*t)
    p.z+=(Math.sign(z)*Math.cos(t*Math.PI)*width*.303+Math.sin(i*3.75+u*6.2)*1.32)*f
    p.x+=f*Math.sin(i*1.32+j*.83)*width*.052
    p.y+=f*Math.sin(i*3.12-j*2.67)*width*.058
    return p.toArray()
   })
   pipe(g,i%5===0?m.silk:m.fiber,path,width/count*(.53+.09*Math.sin(i*4.1)),6,ts*6)
   if(i%2===0){
     const fine=path.map(([x,y,z],j)=>[x+Math.sin(j*2+i)*(i%5?1.72:5.84),y+Math.sin(i*4.3+j)*(i%5?1.9:5.86),z+Math.sign(z)*(2.23+Math.sin(i*3+j)*1.1)])
     pipe(g,m.filament,fine,.32,4,ts*6)
   }
 }
}

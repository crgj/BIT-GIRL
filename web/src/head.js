import {T,V,pi,tau,group,ball,rod,ring,cyl,mesh,pipe,batch,tag,surface} from './parts.js'
import obj from '../assets/canonical_face_model.obj'
import {rad} from './motion.js'

// Two Loop subdivisions over the non-textured canonical topology, with fused eyelids.
function subdivide(v,f){
 const n=v.length,neighbors=v.map(()=>new Set()),edges=new Map(),next=[]
 function split(i,j,k){
   const key=Math.min(i,j)*n+Math.max(i,j)
   let e=edges.get(key)
   if(!e){neighbors[i].add(j);neighbors[j].add(i);e={i,j,o:n+edges.size,other:[]};edges.set(key,e)}
   e.other.push(k);return e.o
 }
 for(const [a,b,c] of f){
   const d=split(a,b,c),e=split(b,c,a),h=split(c,a,b)
   next.push([a,d,h],[b,e,d],[h,e,c],[d,e,h])
 }
 const edgeRing=v.map(()=>[])
 for(const {i,j,other} of edges.values())if(other.length===1){edgeRing[i].push(j);edgeRing[j].push(i)}
 const out=v.map((p,i)=>{
   const border=edgeRing[i]
   if(border.length===2)return p.clone().multiplyScalar(.75).addScaledVector(v[border[0]],.125).addScaledVector(v[border[1]],.125)
   const count=neighbors[i].size,w=count===3?3/16:3/(count*8)
   const res=p.clone().multiplyScalar(1-count*w)
   for(const j of neighbors[i])res.addScaledVector(v[j],w)
   return res
 })
 for(const {i,j,o,other} of edges.values()){
   const edge=V(v[i]).add(v[j]).multiplyScalar(other.length===2?.375:.5)
   if(other.length===2)for(const k of other)edge.addScaledVector(v[k],.125)
   out[o]=edge
 }
 return [out,next]
}
function mask(g,m){
 let v=[],f=[]
 for(const row of obj.split('\n')){
   const [type,...arr]=row.trim().split(/\s+/)
   if(type==='v'){
     let [x,y,z]=arr.map(Number)
     // Open the top edge towards the crown. Narrow lower jaw and soften the nose.
     const nose=Math.exp(-x*x/1.6-y*y/5)
     const width=9.63-1.25*Math.max(0,-y-2)/7
     const chin=Math.max(0,(-y-3)/6)
     const lips=Math.exp(-x*x/4-Math.pow(y+4.35,2)/.88)
     const temple=Math.min(1,Math.max(0,(Math.abs(x)-4.65)/3))
     const offset=13*temple*temple
     v.push(V([x*width,y*9.89-4+chin*6.5,21+z*10.28-8.15*nose+chin*5.1+lips*3.64+offset]))
   }
   if(type==='f')f.push(arr.map(a=>parseInt(a)-1))
 }
 const loops=[[[33,246,161,160,159,158,157,173,133],[33,7,163,144,145,153,154,155,133]],[[263,466,388,387,386,385,384,398,362],[263,249,390,373,374,380,381,382,362]],[[78,191,80,81,82,13,312,311,310,415,308],[78,95,88,178,87,14,317,402,318,324,308]]]
 const lines=[]
 for(const [index,[top,bot]] of loops.entries()){
   const line=[]
   top.forEach((a,i)=>{
     const p=v[a].clone().lerp(v[bot[i]],.5),t=i/(top.length-1)
     if(index<2){p.y-=3.5*Math.sin(pi*t)+1.5*t;p.z+=3.15*Math.sin(pi*t)}
     v[a].copy(p);v[bot[i]].copy(p)
     line.push(p.toArray())
     if(i>0){if(i>1)f.push([top[i-1],bot[i-1],a]);if(i<top.length-1)f.push([a,bot[i-1],bot[i]])}
   })
   lines.push(line)
 }
 // Crown continuation is part of the forehead only.
 let prev=[127,162,21,54,103,67,109,10,338,297,332,284,251,389,356]
 const base=prev.map(i=>v[i])
 for(let r=1;r<=4;r++){
   const t=r/4
   const now=base.map((p,i)=>{
     const weight=Math.sin(i*pi/(base.length-1))
     return v.push(new T.Vector3(p.x*(1+.035*t),p.y+t*(6+23*weight)-6*t*t,p.z-36*t*(.35+weight)))-1
   })
   for(let i=1;i<now.length;i++)f.push([prev[i-1],prev[i],now[i]],[prev[i-1],now[i],now[i-1]])
   prev=now
 }
 for(let n=0;n<3;n++) [v,f]=subdivide(v,f)
 const colors=[]
 for(const p of v){
   const x=Math.abs(p.x),y=p.y
   const gaussian=(a,b,dx,dy)=>Math.exp(-Math.pow((a-x)/dx,2)-Math.pow((b-y)/dy,2))
   const lip=gaussian(4,-44,12,6.3),nose=gaussian(7.7,-19.8,3.6,2.1)
   const eye=gaussian(29,19,15,4.5)
   // Rounded zygomatic pad, softer nasal bridge and tapered jaw.
   p.x*=1-.067*gaussian(38,-61,28,21)+.035*gaussian(44,-8,20,23)
   p.z+=4.6*gaussian(32,9,24,24)+1.6*gaussian(17,-16,13,11)
   p.z-=3.75*gaussian(0,7,11,22)+2.3*gaussian(0,43,19,12)
   p.z+=3.9*gaussian(24,66,32,18)+1.95*gaussian(5,-7,7,6)
   p.z+=2.2*gaussian(5,-40,8,3)+2.37*gaussian(3,-48,11,3.9)-1.75*gaussian(0,-56,12,4)
   p.z+=1.1*gaussian(0,-44,11,1.8)
   p.z+=3.5*gaussian(0,-64,16,9)-1.55*gaussian(0,-86,29,6)
   p.y+=4.5*gaussian(0,-67,50,24)-2.4*gaussian(30,22,23,20)
   p.y-=1.6*gaussian(45,-19,29,19)
   p.z-=2.25*nose
   p.z+=1.4*gaussian(28,22,11,6)+2.4*gaussian(44,-17,16,18)
   p.y+=.3*gaussian(0,-44,5,2.5)
   // Round the alar wings and chin. Recede the upper forehead behind the brow.
   p.z-=10.4*gaussian(14,71,39,23)+2.45*gaussian(7,24,15,12)
   p.z+=3.55*gaussian(11,-17.7,5.9,4.7)+2.3*gaussian(0,-21,7,3)
   p.z+=2.2*gaussian(30,11,16,8)+2.3*gaussian(33,-12,23,16)
   p.z+=3.7*gaussian(0,-75,30,15)-1.8*gaussian(0,-48,11,3.6)
   p.z+=1.15*gaussian(3,-42,13,4.3)-.69*gaussian(0,-45,10,1.88)
   p.y+=4.1*gaussian(0,-83,24,7)-1.4*gaussian(14,-61,23,10)
   p.z-=Math.max(0,x-55)*.27*gaussian(70,24,20,38)
   p.y-=3.4*gaussian(21,96,56,21)
   const d=1-.63*nose-.16*eye-.055*gaussian(15,-24,20,13)
   colors.push(d-.2*lip,d-.39*lip,d-.34*lip)
 }
 const geo=new T.BufferGeometry().setFromPoints(v);geo.setIndex(f.flat());geo.computeVertexNormals()
 geo.setAttribute('color',new T.Float32BufferAttribute(colors,3))
 m.face.vertexColors=true
 const face=mesh(g,geo,m.face)
 // Trace panel joints onto the curved face instead of drawing screen-space lines.
 const ray=new T.Raycaster()
 function project(x,y,fallback){
   ray.set(new T.Vector3(x,y,170),new T.Vector3(0,0,-1))
   const hit=ray.intersectObject(face,false)[0]
   return hit?[x,y,hit.point.z+.29]:fallback
 }
 function seam(points,size,mat){
   const c=new T.CatmullRomCurve3(points.map(V))
   const path=c.getPoints(36).map(p=>project(p.x,p.y,null)).filter(Boolean)
   if(path.length>2)pipe(g,mat,path,size,6,55)
 }
 // Separate molded lip ridges. Fit their rims to the subdivided mask, then
 // loft the small crown between the seam and each edge of the lacquer.
 for(const side of [-1,1]){
   const sections=[]
   for(let i=0;i<=36;i++){
     const t=(i-18)/18,x=t*17.6,k=Math.pow(Math.max(0,1-t*t),.73)
     const seamY=-44.95+-.05*t*t+.29*Math.cos(t*8)
     const ridge=side>0?6.4+1.72*Math.exp(-Math.pow((Math.abs(t)-.31)*5,2)):6.3
     const samples=[]
     for(let j=0;j<=6;j++){
       const q=j/6,y=seamY+side*(.11+ridge*k*q)
       const p=project(x,y,[x,y,70])
       p[2]+=k*((side>0?1.56:1.33)*Math.sin(q*pi)**.72+.48*(1-q))
       samples.push(p)
     }
     sections.push(samples)
   }
   surface(g,m.lip,36,6,(u,v)=>sections[Math.round(u*36)][Math.round((side>0?1-v:v)*6)])
 }
 seam([[-17,-45.05,0],[-11,-45.13,0],[0,-44.64,0],[11,-45.13,0],[17,-45.05,0]],.5,m.lash)
 for(const [i,line] of lines.entries()){
   if(i===2)continue
   const eyelid=i<2
   if(eyelid)for(const p of line)p[1]-=2.4
   seam(line,eyelid?.62:.37,eyelid?m.lash:m.ink)
   if(!eyelid)seam(line.map(([x,y,z])=>[x,y-.5,z]),.33,m.lash)
   if(eyelid){
     const s=i===0?-1:1
     for(let j=0;j<7;j++){
       const h=j*.28
       seam([[s*(17+j*.24),36+h*.14,0],[s*30,37+h,0],[s*40,38+h,0],[s*(49-j*.73),35+h*.43,0]],.235,m.brow)
     }
     const lid=new T.CatmullRomCurve3(line.map(V))
     for(let j=0;j<37;j++){
       const u=(j+.35)/39,q=lid.getPoint(u),p=project(q.x,q.y,null)
       if(p){
         const len=4.6+2.25*Math.sin(u*pi)+.52*Math.cos(j*23)
         pipe(g,m.lash,[p,[p[0]+s*.4,p[1]-1.07,p[2]+len*.5],[p[0]+s*(1-u)*1.94,p[1]-2.55,p[2]+len]],.228,5,5)
       }
     }
   }
 }
 for(const s of [-1,1]){
  for(const line of [
   [[20,96],[45,72],[53,53],[53,38],[58,23],[57,9],[64,6],[70,4]],
   [[57,9],[48,7],[39,-1],[36,-9],[47,-21],[53,-32],[48,-49],[37,-69]],
   [[0,-63],[16,-65],[32,-74]]])
     seam(line.map(([x,y])=>[s*x,y,0]),.382,m.ink)
  for(const [x,y] of [[54,18],[46,50],[39,-6],[47,-51]]){
    const p=project(s*x,y,null);if(p)ball(g,m.dark,p,.74,10)
  }
  const hole=project(s*8.5,-21.6,null)
  if(hole){
    const o=ball(g,m.lash,hole,[3.45,1.44,1.27])
    o.rotation.z=s*.15
  }
  const p=project(63*s,34,null)
  if(p)tag(g,m.head,[p[0]+s*.8,p[1],p[2]+2.15],21.5,16.1,[0,s*1.18,0])
 }
 return face
}
export function makeHead(parent,m){
 const pivot=group(parent,0,1889,-5,'BL-01 / 颈轴')
 const g=group(pivot,0,89,4,"枕架")
 const shell=group(g,0,0,0,"面甲")
 mask(shell,m);batch(shell)
 g.scale.set(1.16,1.037,1.105)
 ball(g,m.carbon,[0,-16,-8],[58,64,49],32)
 cyl(g,m.knit,[0,-77,-10],37,28)
 for(const s of [-1,1]){
   const X=x=>s*x
   const tube=(mat,p,r)=>pipe(g,mat,p.map(([x,y,z])=>[X(x),y,z]),r,10)
   ball(g,m.carbon,[X(41),9,-18],[17,56,42],24)
   for(const x of [19,47]){
     const k=x===19?0:13
     tube(m.carbon,[[x*.78,82-k,22],[x,103-k,9],[x,98-k,-44],[x,70-k,-92+k],[x,20,-113+k],[x,-35,-98+k],[x,-69,-54+k],[22,-88,-14]],5.3)
     tube(m.dark,[[x*.74,71-k,18],[x,95-k,-15],[x,74-k,-59],[x,36,-84+k],[x,-33,-79+k],[20,-80,-21]],2)
   }
   tube(m.carbon,[[61,39,21],[63,52,-14],[54,35,-69],[47,4,-94],[55,-29,-51],[64,-24,-7],[51,-55,0],[22,-80,22]],5.2)
   tube(m.nylon,[[44,54,14],[55,69,0],[55,56,-36],[46,26,-70],[39,-8,-73],[32,-63,-37],[20,-93,-16]],3.5)
   const hose=[[22,-99,-33],[35,-60,-58],[51,-22,-71],[56,30,-59],[53,61,-20],[36,76,22]]
   tube(m.blue,hose,3.85);tube(m.tubing,hose,5.38)
   const curve=new T.CatmullRomCurve3(hose.map(V))
   for(const t of [.13,.38,.53,.78]){
      const a=curve.getPoint(t-.026),b=curve.getPoint(t+.026)
      a.x*=s;b.x*=s
      rod(g,m.nylon,a,b,6.83,6.83,16)
   }
   tube(m.carbon,[[61,8,8],[62,2,-26],[59,-29,-12],[45,-60,13],[12,-81,30]],7)
   tube(m.carbon,[[61,4,-5],[61,52,-19],[48,57,-73],[38,2,-98],[34,-58,-55]],3.9)
   for(let n=0;n<5;n++){
     const y=49-18*n
     cyl(g,m.carbon,[X(50),y,-31],12,25,'x')
     cyl(g,m.dark,[X(64),y,-31],5,6,'x')
   }
   for(let i=0;i<5;i++)tube(i%2?m.silk:m.ink,[[26+i*2,-86,-22],[48,-44,-40+i*3],[57,-5,-47+i*2],[57,45,-8+i*3]],.72)
   for(const [x,y,z,r] of [[64,-7,-2,18],[53,42,-28,13],[43,-14,-59,10],[28,-65,-41,8]]){
     for(const [offset,scale,thick,mat] of [[0,1,17,m.carbon],[9,.99,6,m.hinge],[12,.71,3,m.dark],[14,.63,2,m.carbon]])
       {
         const bezel=cyl(g,mat,[X(x+offset),y,z],r*scale,thick,'x')
         if(x===64){bezel.scale.z=1.01;bezel.rotation.y=s*.065}
       }
     ring(g,m.ink,[X(x+15),y,z],r*.65,.8,'x')
   }
   for(let i=0;i<6;i++){
     const a=i*pi/3
     cyl(g,m.ink,[X(80),-7+14.7*Math.sin(a),-2+14.7*Math.cos(a)],.98,1,'x',.98,8)
   }
   for(const [yy,zz] of [[53,-13],[45,-62],[-44,-59],[13,-91]]){
     const x=zz===-91?48:zz===-13?63:53
     cyl(g,m.carbon,[X(x+3),yy,zz],6.5,9,'x')
     cyl(g,m.ink,[X(x+8),yy,zz],4.3,1.2,'x')
     cyl(g,m.dark,[X(x+9),yy,zz],2.36,1.2,'x',2.36,6)
   }
   for(let n=0;n<6;n++)rod(g,m.dark,[X(20),-44+n*21,-55],[X(44),-34+n*20,-55],2.3)
 }
 for(const [y,z,w] of [[83,-50,48],[40,-80,52],[0,-92,52],[-50,-68,40]])rod(g,m.carbon,[-w,y,z],[w,y,z],3.5)
 batch(g)
 return s=>{shell.position.z=s.mask*1.15;pivot.rotation.order='YXZ';pivot.rotation.y=s.turn*rad;pivot.rotation.x=s.nod*rad;return pivot}
}

import {T,V,pi,tau,group,mesh,ball,rod,ring,cyl,pipe,box,batch,tag,bolt,stripe,contact,place} from './parts.js'
import {toolPath,rad} from './motion.js'
import {cable} from './flex.js'
function rotary(g,m,r,w){
 cyl(g,m.gun,[0,0,0],r,w,'z')
 for(const s of [-1,1]){
  const z=w*.5*s
  cyl(g,m.dark,[0,0,z],r*1.01,11,'z')
  ring(g,m.titanium,[0,0,z+s*5],r*.85,3.5)
  cyl(g,m.gun,[0,0,z+s*6],r*.67,6,'z')
  cyl(g,m.dark,[0,0,z+s*9],r*.45,3,'z')
  for(let j=0;j<8;j++)bolt(g,m,[r*.742*Math.cos(j*pi/4),r*.742*Math.sin(j*pi/4),z+s*7],r*.055)
 }
}
export function arm(scene,m){
 const rails=group(scene,0,0,0,'360° / 直驱环轨')
 for(let i=0;i<8;i++){
   const a=tau*i/8
   const x=920*Math.cos(a),z=920*Math.sin(a)
   cyl(rails,m.gun,[x,2936,z],20,764)
   for(const y of [2560,2594,3180])cyl(rails,m.alloy,[x,y,z],35,21)
   const f=group(rails,x,2570,z);f.rotation.y=pi/2-a
   box(f,m.gun,[0,0,0],[112,36,85],6)
 }
 for(const x of [-36,36]){
  for(const y of [2487,2533])ring(rails,m.alloy,[0,y,0],920+x,9,'y')
  const race=mesh(rails,new T.CylinderGeometry(920+x,920+x,34,144,1,true),m.titanium,[0,2510,0])
  race.material.side=T.DoubleSide
 }
 ring(rails,m.dark,[0,2509,0],920,23,'y')
 for(let i=0;i<72;i++){
   const a=tau*i/72
   cyl(rails,m.seal,[920*Math.cos(a),2486,920*Math.sin(a)],6,9,'y',6,8)
 }
 rails.position.y=-292;batch(rails)
 const car=group(scene,0,0,0,'回转滑座')
 box(car,m.ceramic,[0,59,0],[269,132,161],38)
 stripe(car,m,[0,61,81],126,30)
 for(const s of [-1,1]){
   for(const k of [-1,1]){
     const x=94*s,z=84*k
     for(const y of [24,87]){
       cyl(car,m.dark,[x,y,z],21,24,'z')
       cyl(car,m.titanium,[x,y,z+13*k],17,9,'z')
       bolt(car,m,[x,y,z+18*k],6)
     }
   }
   pipe(car,m.dark,[[113*s,75,0],[151*s,44,4],[140*s,-13,6],[89*s,-42,8],[32*s,-43,0]],7)
   ring(car,m.gun,[145*s,13,5],7.8,2.5,'y')
 }
 for(const y of [-3,-15,-34,-55])cyl(car,y===-34?m.titanium:m.dark,[0,y,0],80+y*.15,11)
 batch(car)
 for(const x of [-91,91])for(const z of [-83,83])cyl(car,m.gun,[x,53,z],27,19,'z')
 const first=toolPath({orbit:0,retreat:0,...Object.fromEntries(Array.from({length:6},(_,i)=>['j'+i,0]))})
 const dimensions=[68,57,49,47,42,32,22],links=[]
 for(let i=0;i<7;i++){
   const len=V(first[i]).distanceTo(V(first[i+1]))
   const link=group(scene,0,0,0,'J'+(i+1)),r=dimensions[i]
   links.push(link)
   if(i===6){
    for(const [y,r,h,mat] of [[8,34,18,m.dark],[22,30,12,m.alloy],[47,27,39,m.white],[68,23,9,m.gun],[80,19,16,m.titanium]])cyl(link,mat,[0,y,0],r,h)
    box(link,m.dark,[0,86,0],[52,20,25],4)
    for(const x of [-1,1])bolt(link,m,[x*15,86,13],4)
   }else{
    const long=i===1||i===2
    cyl(link,m.gun,[0,len/2,0],r*.77,len)
    cyl(link,i<4?m.white:m.alloy,[0,len/2,0],r,len*.73,'y',r*.88,40)
    for(const a of [.14,.18,.78,.84]){
      cyl(link,m.dark,[0,len*a,0],r*(1.02-.13*a),len>200?9:6)
      cyl(link,m.titanium,[0,len*a+2,0],r*(1.027-.13*a),2)
    }
    if(long){
      for(const s of [-1,1]){
        box(link,m.dark,[0,len*.5,r*.94*s],[23,132,7],3)
        box(link,m.ice,[0,len*.5,r*s],[7,105,3],1.4)
        for(const y of [.29,.71])bolt(link,m,[0,y*len,r*s],4)
      }
      pipe(link,m.dark,[[-r*.4,13,0],[-r*1.28,63,0],[-r*1.2,len*.68,0],[-r*.7,len-17,0]],6)
    }
    if(i>0)rotary(link,m,r+7,r*1.65)
   }
   batch(link)
 }
 const fingers=[]
 for(const side of [-1,1]){
   const f=group(links[6],0,0,0,'平行夹指')
   box(f,m.gun,[side*4,109,0],[9,43,15],2)
   box(f,m.alloy,[0,134,0],[7,22,10],2)
   box(f,m.seal,[-side*3,140,0],[3,10,12],1)
   for(const y of [103,118])bolt(f,m,[side*4,y,8],2)
   batch(f);fingers.push(f)
 }
 const hoses=[cable(scene,m.dark,8,28),cable(scene,m.gun,4.7,28)]
 return s=>{
   const path=toolPath(s)
   car.position.copy(V(path[0]));car.rotation.y=(s.orbit+60)*rad
   for(let i=0;i<7;i++){
     const a=V(path[i]),b=V(path[i+1]),y=b.sub(a).normalize()
     const guide=i===6?path.up:V([Math.sin((s.orbit-17)*rad),0,Math.cos((s.orbit-17)*rad)])
     if(Math.abs(guide.dot(y))>.996)guide.set(0,1,0)
     const x=V(y).cross(guide).normalize(),z=V(x).cross(y)
     const frame=i===6?new T.Matrix4().makeBasis(z,y,x.negate()):new T.Matrix4().makeBasis(x,y,z)
     links[i].position.copy(a);links[i].quaternion.setFromRotationMatrix(frame)
   }
   fingers[0].position.x=-s.jaw/2-4;fingers[1].position.x=s.jaw/2+4
   hoses.forEach((fn,i)=>{
    const offset=(v,k)=>V(v).add(V([0,k,32+i*12]).applyAxisAngle(V([0,1,0]),s.orbit*rad)).toArray()
    fn([offset(path[3],0),offset(path[4],44),offset(path[5],27),offset(path[6],4)])
   })
   return path[7]
 }
}

import {T,pi,group,mesh,ball,cyl,pipe,batch,ring,rod} from './parts.js'
import {rad} from './motion.js'

// Elliptical loft rings from wrist towards the knuckles. UVs follow the braid.
function loft(g,mat,levels){
 const pos=[],uv=[],faces=[],sides=32
 const profile=new T.CatmullRomCurve3(levels.map(v=>new T.Vector3(...v)))
 const count=levels.length*3
 for(let j=0;j<=count;j++){
   const {x:y,y:w,z:d}=profile.getPoint(j/count)
   for(let i=0;i<=sides;i++){
     const a=i*2*pi/sides,b=j*(sides+1)+i,c=b+sides+1
     pos.push(w*Math.cos(a),y,d*Math.sin(a));uv.push(i/sides,1-j/count)
     if(i<sides&&j<count)faces.push(b,b+1,c,b+1,c+1,c)
   }
 }
 const geo=new T.BufferGeometry()
 geo.setAttribute('position',new T.Float32BufferAttribute(pos,3));geo.setAttribute('uv',new T.Float32BufferAttribute(uv,2))
 geo.setIndex(faces);geo.computeVertexNormals()
 return mesh(g,geo,mat)
}
function pivot(g,m,r){
 cyl(g,m.dark,[0,0,0],r*.8,r*2,'x')
 for(const s of [-1,1]){
   const x=s*r*.84
   cyl(g,m.hinge,[x,0,0],r*.87,r*.41,'x')
   cyl(g,m.carbon,[s*r*1.05,0,0],r*.43,r*.13,'x')
   cyl(g,m.ink,[s*r*1.12,0,0],r*.22,r*.12,'x',r*.22,6)
   rod(g,m.hinge,[x,0,0],[x*.9,-r*.96,0],r*.23,r*.3)
 }
 cyl(g,m.hinge,[0,-r*.89,0],r*1.05,r*.92,'y',r*.96)
 ring(g,m.white,[0,-r*1.31,0],r*.91,r*.07,'y')
}
export function makeHand(hand,s,m){
 const cover=group(hand,0,0,0,'掌壳')
 loft(cover,m.carbon,[[5,14,10],[-5,16,12],[-25,23,15],[-48,30,13],[-58,27,10],[-61,22,6],[-63,1,1]])
 for(const u of [-1,1]){
   pipe(hand,m.nylon,[[u*13,1,3],[u*18,-17,5],[u*26,-41,5],[u*25,-56,4]],2.3)
   cyl(hand,m.dark,[u*24,-39,9],1.2,2,'z')
 }
 ball(hand,m.knit,[0,-38,-10],[25,21,4])
 for(let i=0;i<3;i++)pipe(hand,m.dark,[[-18,-28-i*8,-11],[-4,-26-i*8,-14.7],[13,-31-i*8,-13],[22,-34-i*8,-9]],.53,6)
 cyl(hand,m.hinge,[0,-3,0],18,11)
 for(let i=0;i<10;i++){
   const a=2*pi*i/10
   rod(hand,m.ink,[17*Math.sin(a),-3,17*Math.cos(a)],[18.6*Math.sin(a),-3,18.6*Math.cos(a)],1.25)
 }
 const fingers=[]
 for(let i=0;i<5;i++){
   const thumb=i===4,k=i-1.5
   let chain=group(hand,thumb?-20*s:k*14.5*s,thumb?-20:-59+1.6*k*k,thumb?-1:1,thumb?'拇指':['食指','中指','无名指','小指'][i])
   chain.rotation.z=thumb?-s*.66:s*k*.066
   if(thumb)chain.rotation.y=-s*.91
   for(let j=0;j<3;j++){
     const len=[30,23,17.5][j]*[.99,1.08,1,.81,.87][i]
     const p=group(chain,0,0,0,'指节 '+(j+1)),r=[6.25,5.34,4.7][j]*(thumb?1.19:i===3?.88:1)
     fingers.push({p,j,thumb})
     pivot(p,m,r)
     loft(p,m.carbon,[[-r*.74,r*.72,r*.81],[-r*1.25,r*.91,r*.95],[-len*.61,r*.95,r*.99],[-len*.89,r*.8,r*.89],[-len,r*.68,r*.64]])
     if(j===2)ball(p,m.carbon,[0,-len+.9,0],[r*.79,5,r*.81],18)
     for(const u of [-1,1])rod(p,m.ink,[u*r*.89,-r,0],[u*r*.74,-len+r*.24,0],.53)
     if(!j)cyl(p,m.dark,[0,-3,r*.98],1.2,1.2,'z')
     batch(p);chain=group(p,0,-len,0)
   }
 }
 batch(cover)
 return st=>{
   hand.rotation.z=-s*.16
   hand.rotation.y=-s*.025
   for(const {p,j,thumb} of fingers)p.rotation.x=-.015-st.grasp*rad*(thumb?[.37,.71,.69]:[.78,1,.62])[j]
 }
}

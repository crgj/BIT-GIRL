import {T,V,pi,tau,group,ball,rod,cyl,ring,pipe,box,batch,tag,bolt,surface,stripe,canvasMap} from './parts.js'
import {lit} from './optics.js'
import {halo} from './film.js'

// Modelled service channels are grouped with their host wall. They move out of
// the viewing frustum with that wall when the user orbits outside the room.
export function bays(sides,m){
 const stand=lit(0x6686a5,.95),warning=lit(0xffc586,1.08)
 const panel=canvasMap(1024,1024,c=>{
   c.fillStyle='#0c161e';c.fillRect(0,0,1024,1024)
   let seed=1841
   function random(){seed=seed*16807%2147483647;return seed/2147483647}
   for(let i=0;i<9;i++){
     const x=i*115
     c.fillStyle='#16232c';c.fillRect(x,0,110,1024)
     c.fillStyle='#22333e';c.fillRect(x+1,0,2,1024)
     for(let j=0;j<26;j++){
       const y=j*40+1
       c.fillStyle=j%4?'#101a22':'#1b2932';c.fillRect(x+8,y,91,36)
       c.fillStyle='#080e14';c.fillRect(x+16,y+14,72,8)
       for(let n=0;n<9;n++){
         c.fillStyle=random()>.953?(random()>.82?'#97694b':'#4c8097'):'#24323c'
         c.fillRect(x+19+n*8,y+16,4,3)
       }
     }
   }
 })
 const led=lit(0xffffff,.67);led.map=panel
 const pilot=[lit(0xa9d6ff,.68),lit(0xffd5b6,.68),lit(0xa9d6ff,1.44),lit(0xffd5b6,1.44)]
 const pane=new T.MeshPhysicalMaterial({color:0x263c49,metalness:.42,clearcoat:1,roughness:.155,transparent:true,opacity:.22,depthWrite:false})
 pane.name='smokedPartition'
 for(const [wall,x,z,ang,n] of sides){
   const bay=group(wall,x,0,z,'检修廊道')
   bay.rotation.y=ang
   for(let i=0;i<n;i++){
     const a=(i-(n-1)/2)*594
     tag(bay,led,[a,1320,1],574,2310)
     for(const u of [-1,1]){
       const px=a+u*254
       box(bay,m.gun,[px,1430,75],[18,2790,75])
       box(bay,m.titanium,[px+9,1490,116],[3,2610,3])
       for(let j=0;j<6;j++)box(bay,m.ink,[px,401+j*374,120],[28,25,17])
     }
     if(i%2===0){
       for(let j=0;j<4;j++){
         const xp=a-168+j*95,y=670+j%2*245
         cyl(bay,j%2?m.gun:m.alloy,[xp,y,67],26,398,'y',26,12)
         for(const k of [-198,154,198])cyl(bay,m.dark,[xp,y+k,67],31,28,'y',31,12)
         pipe(bay,m.gun,[[xp,y+208,67],[xp,y+670,67],[xp+30,1974,53],[xp+30,2473,68]],8,6,9)
       }
       box(bay,m.dark,[a,1602,90],[390,203,52],8)
       box(bay,m.wall,[a,1615,118],[360,159,8])
       for(let u=0;u<9;u++)box(bay,u===4?warning:stand,[a-136+u*32,1565,124],[9,4,3])
     }else{
       for(let j=0;j<6;j++){
         const y=716+j*235
         box(bay,m.dark,[a,y,104],[429,54,122],5)
         for(let k=-3;k<4;k++){
           cyl(bay,m.gun,[a+k*49,y+73,127],13,92,'y',13,10)
           cyl(bay,m.ink,[a+k*49,y+116,127],16,16,'y',16,8)
         }
         box(bay,stand,[a+87,y,168],[62,2,2])
       }
     }
     box(bay,m.seal,[a,2450,86],[589,154,162],12)
     box(bay,i%3?stand:m.light,[a,2375,142],[260,4,55])
     tag(bay,pane,[a,1490,185],591,2920)
     for(let j=0;j<5;j++){
       const h=778+((139*i+307*j)%1444),px=a+193*Math.sin(i+j*4)
       const gloss=pilot[((i+j)%4?0:1)+(j===0?2:0)]
       box(bay,gloss,[px,h,188],[j%2?19:7,4,1])
       if(j<2)halo(bay,px,h,198,114,66,(i+j)%4?0x94cfff:0xffceac,.16)
     }
     if(i%2===1){
       box(bay,m.light,[a-120,2188,190],[207,14,1])
       halo(bay,a-120,2188,207,572,157,0x9bcbff,.25)
     }
     for(const k of [-1,1])box(bay,m.gun,[a+295*k,1445,185],[12,2900,17])
     box(bay,m.gun,[a,530,183],[590,36,24])
     if(i%3!==1){
       box(bay,m.titanium,[a-184,1795,191],[7,915,3])
       box(bay,stand,[a-191,1795,194],[2,350,2])
       halo(bay,a-191,1980,235,180,145,0x90c8ff,.071)
     }
   }
   batch(bay)
 }
}
export function service(g,m){
 const plenum=group(g,0,-597,0,'地沟驱动及回流泵')
 // Variable frequency drive with cooling fins, pump and return manifolds.
 box(plenum,m.dark,[0,696,-220],[1348,142,304],14)
 for(let k=0;k<3;k++){
    const x=-385+k*385
    box(plenum,m.gun,[x,702,-372],[343,102,38],5)
    for(let n=0;n<8;n++){
      const px=x-136+n*38
      box(plenum,m.dark,[px,705,-391],[31,69,12],2)
      box(plenum,n===k+1?m.ice:m.ink,[px,726,-398],[14,4,1])
    }
 }
 box(plenum,m.gun,[77,348,-302],[341,345,279],33)
 box(plenum,m.titanium,[77,348,-440],[317,312,25],11)
 for(const a of [-1,1])for(const b of [-1,1])bolt(plenum,m,[77+a*137,348+b*136,-455],9)
 cyl(plenum,m.gun,[458,344,-211],152,345,'x')
 for(let j=0;j<34;j++){
   const a=j*tau/34
   box(plenum,m.alloy,[463,344+151*Math.cos(a),-211+151*Math.sin(a)],[265,12,6]).rotation.x=a
 }
 for(const x of [288,323,607,639])cyl(plenum,m.titanium,[x,344,-211],157,18,'x')
 box(plenum,m.dark,[-442,330,-287],[307,374,210],12)
 box(plenum,m.vent,[-442,330,-393],[270,316,4])
 for(let j=0;j<19;j++)box(plenum,m.alloy,[-442,190+j*16,-392],[273,3,5])
 box(plenum,m.gun,[0,112,-215],[1440,56,413],10)
 for(const s of [-1,1]){
   for(let i=0;i<4;i++){
     const x=s*(233+i*42)
     const nodes=[[145*s,235+i*58,-385],[x,225+i*42,-443],[s*(695-i*75),228+i*46,-451],[s*(715-i*72),585,-417],[s*(772-i*55),767,-318]]
     pipe(plenum,i%2?m.alloy:m.dark,nodes,11.5)
     for(const p of [nodes[1],nodes[3]])cyl(plenum,m.titanium,p,16,29,'x',16,8)
     if(!(i%2))pipe(plenum,m.tubing,nodes,14)
   }
   for(let k=0;k<5;k++){
     const a=920+k*22
     pipe(g,m.dark,[[s*(844+k*20),795,235],[s*a,650,232],[s*a,530,109],[s*(803+k*5),520,-109],[s*831,786,-111]],7)
     cyl(g,m.gun,[s*a,614,208],10,26)
   }
 }
 batch(plenum)
 // Swept shoulder line of the desk wraps around the outside of each wing.
 // A single S curve carries the lighting insert and the parallel contour ribs.
 for(const s of [-1,1]){
   const path=(t,u)=>{
     const a=Math.max(0,(t-.76)/.24)*pi*.5
     const x=t<.76?344+737*t/.76:1081+221*Math.sin(a)
     const ramp=T.MathUtils.smootherstep(x,370,670)
     const y=886+84*ramp+u*32
     const z=401-306*(1-Math.cos(a))-u*u*22
     return [s*x,y,z]
   }
   const wing=group(g)
   const position=(t,u)=>{
     const angle=t*pi
     return [s*(1081+221*Math.sin(angle)),861+135*u,95+306*Math.cos(angle)]
   }
   surface(wing,m.ceramic,64,9,(t,u)=>position(s>0?t:1-t,u))
   for(const y of [859,991,996,1001]){
     pipe(wing,y<990?m.alloy:m.titanium,Array.from({length:41},(_,k)=>position(k/40,(y-861)/135)),3,8,64)
   }
   const cap=cyl(wing,m.ceramic,[s*1081,999,95],215,12)
   cap.scale.z=1.402
   for(let i=0;i<23;i++)for(let j=0;j<6;j++){
     const u=(i+(j%2)*.5)*.011
     const p=position(u,.278+j*.077)
     const n=[s*Math.sin(pi*u),0,Math.cos(pi*u)]
     rod(wing,m.seal,p,p.map((x,k)=>x+n[k]*2),3.16,3.16,7)
   }
   batch(wing)
   surface(g,m.ceramic,78,14,(t,u)=>{
     const p=path(s<0?t:1-t,u)
     p[1]-=98*(1-u);p[2]+=4*Math.sin(pi*u);return p
   })
   for(let i=0;i<7;i++)pipe(g,i===0?m.gun:i%3?m.white:m.titanium,Array.from({length:53},(_,j)=>path(j/52,i/6)),i===0?3:1.65,6,100)
   for(let j=0;j<5;j++)for(let i=0;i<34;i++){
     const x=s*(830+i*8.8+4.4*(j%2))
     if(i===0&&j%2===0)continue
     cyl(g,m.seal,[x,902+10*j,406],3.36,3,'z',3.36,8)
   }
   box(g,m.gun,[s*660,913,405],[131,41,5],9)
   box(g,m.seal,[s*660,913,409],[97,25,5],8)
   box(g,m.ice,[s*660,913,412],[64,4,3],1)
   halo(g,s*660,913,414,154,41,0x5bcfff,.44)
   for(const x of [497,546,754,1152])bolt(g,m,[s*x,x<=546?871:906,406],4)
 }
 // Carriage stops and lock collars at panel interfaces.
 for(const s of [-1,1]){
   const x=s*224
   for(const z of [14,616]){
     cyl(g,m.titanium,[x,935,z],24,40,'z')
     ring(g,m.dark,[x,935,z+15],23,2.1)
   }

   for(let j=0;j<9;j++)bolt(g,m,[s*(474+j*78),1052,-293],5,'y')
 }
 for(const [x,r] of [[-1107,25],[-1090,66],[-1083,81],[-1056,96],[-829,82],[-818,37]]){
    cyl(g,m.gun,[x,1206,11],r,8,'x')
    ring(g,m.titanium,[x-4,1206,11],r,2,'x')
 }
 for(const x of [-1054,-822]){
   for(let i=0;i<12;i++){
    const a=tau*i/12
    bolt(g,m,[x,1206+129*Math.sin(a),11+129*Math.cos(a)],4,'x')
   }
 }
 pipe(g,m.alloy,[[-1114,1078,-115],[-1112,1329,-122],[-1008,1365,-114],[-876,1364,-98],[-794,1324,-102],[-788,1076,-102]],11)
 for(let j=0;j<3;j++){
   const x=997+j*51
   cyl(g,m.white,[x,1189,77],20,141)
   cyl(g,m.gun,[x,1119,77],21,16)
   cyl(g,m.alloy,[x,1265,77],22,21)
   pipe(g,m.alloy,[[x,1260,76],[x,1297,66],[x,1299,19],[x,1262,-8]],9)
   box(g,m.titanium,[x,1196,-10],[50,173,41],4)
 }
 for(const x of [771,887]){
   for(const y of [1116,1299,1326,1361]){
     cyl(g,m.titanium,[x,y,96],y>1350?22:48,8,'y')
     ring(g,m.gun,[x,y-3,96],y>1350?21:46,2.1,'y')
   }
 }
 for(let i=0;i<3;i++){
   const x=563+55*i
   pipe(g,m.alloy,[[x,1055,92],[x,1221,29],[x+92,1283,36],[x+107,1216,47]],9)
   for(const y of [1122,1142])cyl(g,m.gun,[x,y,65],14,17,'y',14,6)
 }
}

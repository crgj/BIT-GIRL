import {service} from './plant.js'
import {T,V,pi,tau,group,mesh,ball,rod,cyl,ring,pipe,box,batch,tag,bolt,stripe,contact,surface} from './parts.js'
import {cable,solveSpan,flexGuides} from './flex.js'
export function bench(scene,m){
 const g=group(scene,0,0,0,'B4-01 / 白色滑台')
 g.position.set(120,84,0)
 const carrier=group(scene,0,0,0,'背挂托盘')
 for(const s of [-1,1]){
   const x=s*813
   box(g,m.titanium,[x,28,200],[268,42,1368],19)
   for(const z of [-384,775]){
    contact(g,[x,3,z],790,900)
    for(const i of [-1,1])bolt(g,m,[x+i*80,50,z],12,'y')
   }
   cyl(g,m.ceramic,[x,182,0],112,280)
   cyl(g,m.alloy,[x,440,0],85,319)
   cyl(g,m.gun,[x,-43,200],70,84)
   for(const y of [62,290,495,600])cyl(g,m.gun,[x,y,0],y===495?89:110,9)
   cyl(g,m.ceramic,[x,577,0],105,172,'y',118)
   for(const d of [-1,1]){
     rod(g,m.white,[x,593,0],[x+d*245,853,0],63,83)
     rod(g,m.gun,[x,620,-121],[x+d*231,853,-155],29)
   }
   // Topographic layered skins over the two equipment wings.
   box(g,m.alloy,[x,874,0],[730,64,768],31)
   box(g,m.ceramic,[x,920,0],[760,153,790],75)
   box(g,m.relief,[x,992,0],[737,88,768],43)
   for(let j=0;j<5;j++)box(g,m.white,[x,1015+j*4,0],[725-j*13,24,758-j*11],11)
   box(g,m.titanium,[x,1043,0],[636,18,637],8)
   for(const a of [0,1,2]){
     const y=973+a*7
     pipe(g,a===0?m.gun:m.white,[[x+s*368,y,-211],[x+s*370,y,270],[x+s*326,y,367],[x+s*271,y,390],[x+s*99,y,392],[x-s*85,y,392],[x-s*272,y-4,389],[x-s*346,y-39,367],[x-s*397,y-48,352]],a?2.2:3.2,8,55)
   }

   for(let n=0;n<9;n++){
    const xp=Math.abs(x)
    pipe(g,m.white,[[s*(xp+230),1015+n*2,378-n*4],[s*(xp-165),1017+n*1.6,382-n*4],[s*506,999+n*3,363-n*3],[s*439,934+n*4,363-n*1.6],[s*318,930+n*3,363-n*1.7]],2.1)
   }
   for(const y of [285,382])pipe(g,m.dark,[[x,848,0],[x+141*s,759,46],[x+s*118,625,60],[x+s*126,y,0],[x,y-46,0]],10)
   for(const j of [-1,1])bolt(g,m,[x+208*j,1053,277],7,'y')
 }
 box(g,m.white,[0,850,0],[1580,78,681],28)
 box(g,m.white,[0,891,0],[1030,100,716],27)
 // Fixed bed plus a nested rail. The outer casting never scales with travel.
 const slider=group(scene,120,84,0,'伸缩导轨')
 box(g,m.gun,[0,862,270],[537,36,770],14)
 box(g,m.ceramic,[0,887,295],[550,48,745],20)
 box(g,m.gun,[0,902,283],[510,22,716],7)
 box(slider,m.alloy,[0,886,475],[534,32,650],12)
 for(let n=0;n<49;n++)box(slider,n%3?m.seal:m.dark,[0,919,10+n*16],[375,29,13],4)
 for(const s of [-1,1]){
   rod(g,m.alloy,[s*223,939,-270],[s*223,939,626],15)
   rod(slider,m.alloy,[s*223,939,62],[s*223,939,790],11)
   for(let j=0;j<7;j++)bolt(slider,m,[s*252,903,172+j*96],5,'y')
   cyl(slider,m.gun,[s*223,936,789],17,22,'z')
   bolt(slider,m,[s*224,899,814],8)
 }
 box(slider,m.titanium,[0,897,784],[546,71,56],18)
 batch(slider)
 box(g,m.dark,[-292,898,366],[97,67,26],10)
 tag(g,m.logo,[-292,898,380],62,38)
 const carriage=group(carrier,120,84,0)
 box(carriage,m.dark,[0,944,0],[844,47,575],12)
 box(carriage,m.titanium,[0,972,0],[900,16,600],7)
 for(const s of [-1,1]){
   box(carriage,m.gun,[s*366,984,0],[38,15,500],7)
   for(let i=-2;i<=2;i++)bolt(carriage,m,[s*366,993,i*94],6,'y')
 }
 batch(carriage)
 contact(carriage,[0,982,0],755,499,.41)
 // Load path on the posterior side of the robot.
 const blade=group(carrier,0,0,0,'背部悬臂')
 blade.rotation.y=22*pi/180
 box(blade,m.gun,[83,1080,-185],[172,30,147],12)
 for(const a of [-1,1])for(const b of [-1,1])bolt(blade,m,[83+64*a,1096,-185+50*b],7,'y')
 const loft=new T.CatmullRomCurve3([[83,1092,-185],[60,1180,-190],[29,1315,-213],[29,1480,-190],[14,1602,-155],[0,1652,-126]].map(V))
 surface(blade,m.white,32,48,(t,u)=>{
   const q=loft.getPoint(u),h=-tau*t
   return [q.x+(23+39*(1-u)**5+8*u**7)*Math.cos(h),q.y,q.z-(17+27*(1-u)**4)*Math.sin(h)]
 })
 cyl(blade,m.dark,[0,1652,-132],30,95,'x')
 for(const a of [-1,1]){
   cyl(blade,m.carbon,[a*48,1652,-132],26,6,'x')
   cyl(blade,m.ink,[a*52,1652,-132],13,4,'x')
   rod(blade,m.dark,[a*33,1652,-132],[a*28,1652,-52],13)
 }
 box(blade,m.carbon,[0,1652,-84],[92,60,60],14)
 batch(blade)
 // Creel, reduction drive and tension wheels.
 const reel=group(g,-938,1206,11)
 cyl(reel,m.fabric,[0,0,0],112,212,'x')
 for(let i=-20;i<=20;i++)ring(reel,m.fiber,[i*5,0,0],112,1.14,'x')
 for(const s of [-1,1]){
  cyl(reel,m.glass,[s*111,0,0],145,9,'x')
  ring(reel,m.alloy,[s*115,0,0],145,3,'x')
  cyl(reel,m.gun,[s*130,0,0],34,54,'x')
  for(let i=0;i<8;i++)bolt(reel,m,[s*158,25*Math.sin(i*pi/4),25*Math.cos(i*pi/4)],3,'x')
  box(g,m.alloy,[-938+s*139,1130,11],[17,170,64],8)
 }
 const wheels=[]
 for(const [i,[x,y]] of [[-755,1140],[-673,1245],[-566,1173]].entries()){
   const f=group(g,x,y,140);wheels.push(f)
   box(g,m.gun,[x,y-43,43],[33,(y-1030)*1.3,62],8)
   cyl(f,m.gun,[0,0,0],39,128,'z')
   for(const z of [33,66])cyl(f,m.titanium,[0,0,z],51,11,'z')
   cyl(f,m.dark,[0,0,76],15,12,'z')
   for(let j=0;j<4;j++)bolt(f,m,[27*Math.cos(j*pi/2),27*Math.sin(j*pi/2),73],4)
   batch(f)
 }
 box(g,m.glass,[-646,1149,123],[306,189,236],18)
 const guidePoints=[[-919,1239,116],[-770,1093,183],[-714,1194,180],[-690,1286,182],[-654,1282,181],[-585,1133,181],[-531,1154,181],[-521,1197,181]]
 const feed=cable(g,m.fiber,2,6*(guidePoints.length-1))
 // Blue fluid manifold, removable filter housings and paired returns.
 // Shrouds and flange bolts for each rotary tensioner.
 for(const [x,y] of [[-755,1140],[-673,1245],[-566,1173]]){
   cyl(g,m.alloy,[x,y,229],43,14,'z')
   for(const r of [11,30,36,43])ring(g,m.titanium,[x,y,236],r,1.35)
   bolt(g,m,[x,y,239],8)
   for(let k=0;k<6;k++)bolt(g,m,[x+33*Math.sin(k*pi/3),y+33*Math.cos(k*pi/3),237],2.4)
 }
 for(const s of [-1,1]){
   const x=-938+s*149
   box(g,m.glass,[x,1191,20],[34,273,283],16)
   for(const dy of [1090,1303])for(const z of [-89,129])bolt(g,m,[x+s*18,dy,z],6,'x')
   for(const z of [-98,139])box(g,m.titanium,[x,1061,z],[68,14,68],7)
   const path=[[x,1103,163],[x,1259,166],[x,1334,134],[x,1358,43],[x,1347,-64],[x,1280,-116],[x,1102,-116]]
   pipe(g,m.alloy,path,5)
   pipe(g,m.glass,path,9)
 }
 const fluids=[]
 for(const s of [-1,1]){
  const x=829+58*s
  cyl(g,m.glass,[x,1202,96],45,245)
  ring(g,m.alloy,[x,1284,96],44,2.7,"y")
  const fluid=cyl(g,m.blue,[x,1167,96],39,164)
  fluid.userData.moving=true;fluids.push(fluid)
  for(const y of [1093,1315]){
   cyl(g,m.titanium,[x,y,96],51,24);cyl(g,m.dark,[x,y+14,96],47,6)
  }
  for(let j=0;j<17;j++)box(g,m.white,[x-15,1116+10*j,140],[j%4?8:16,1.2,2])
  cyl(g,m.gun,[x,1343,96],19,45)
  const nodes=[[x,1360,96],[x,1395,-16],[x-75,1398,-78],[572+45*s,1260,-108],[572+45*s,1115,-38]]
  pipe(g,m.glass,nodes,10);pipe(g,m.blue,nodes,3)
  cyl(g,m.alloy,[572+45*s,1100,-38],18,67)
  for(let i=0;i<2;i++){
    const xp=998+i*56+s*14
    cyl(g,m.ceramic,[xp,1162,-136],12,148)
    cyl(g,m.dark,[xp,1243,-136],15,22)
  }
 }
 box(g,m.titanium,[845,1094,-8],[535,76,301],15)
 box(g,m.gun,[1035,1248,-148],[173,34,77],12)
 for(let i=0;i<6;i++){
   const x=592+58*i
   cyl(g,m.alloy,[x,1115,205],18,67,'z')
   ring(g,m.seal,[x,1115,239],14,3)
   pipe(g,m.gun,[[x,1115,241],[x,1088,277],[x+28,1073,267],[x+29,1072,119]],6)
 }
 for(const s of [-1,1]){
   for(let i=0;i<2;i++){
     const x=s*(524+56*i)
     pipe(g,m.alloy,[[x,1075,198],[x,1162,143],[x+s*71,1155,-36],[x+s*212,1143,-84],[x+s*212,1049,-103]],8.7)
     cyl(g,m.titanium,[x,1075,196],18,54);cyl(g,m.gun,[x,1094,196],15,12)
     cyl(g,m.alloy,[x,1077,262],19,72,'z')
     cyl(g,m.dark,[x,1077,300],16,7,'z')
     ring(g,m.titanium,[x,1077,304],10,3)
   }
   box(g,m.gun,[s*665,1061,251],[396,18,97],6)
   for(let i=0;i<6;i++)bolt(g,m,[s*(476+i*67),1071,284],4,'y')
 }
 // Duplicate the visible return gauges and extend two bent return lines at the back.
 for(const s of [-1,1]){
    const x=829+58*s
    cyl(g,m.glass,[x,1202,-87],39,229)
    cyl(g,m.blue,[x,1179,-87],29,141)
    for(const y of [1096,1306,1322])cyl(g,m.alloy,[x,y,-87],41,13)
    pipe(g,m.alloy,[[x,1330,-87],[x,1380,-87],[x+33,1404,-17],[x+140,1405,-9],[x+191,1371,-18],[x+200,1279,-11]],11,12,37)
    for(const d of [-1,1]){
      const px=s*(659+70*d)
      box(g,m.glass,[px,1115,225],[121,134,199],25)
      cyl(g,m.titanium,[px,1114,327],38,12,'z')
      for(const r of [12,27,34])ring(g,m.alloy,[px,1114,336],r,1.3)
      for(const j of [-1,1])for(const k of [-1,1])bolt(g,m,[px+j*47,1115+k*48,326],4)
    }
 }
 service(g,m)
 batch(reel);batch(carrier);batch(g)
 // Sliding inspection mast and independent comb carriage.
 const mast=group(scene,-596,0,-130,'检测相机')
 const shaft=cyl(mast,m.titanium,[0,1501,0],21,934);shaft.userData.moving=true
 const optics=group(mast)
 cyl(optics,m.dark,[0,1940,0],31,73)
 box(optics,m.dark,[38,1932,0],[125,85,94],9)
 for(const [x,r] of [[99,32],[128,37],[143,30]])cyl(optics,m.gun,[x,1932,0],r,29,'x')
 cyl(optics,m.ice,[160,1932,0],12,3,'x')
 box(optics,m.gun,[0,1748,0],[76,84,74],9)
 const comb=group(optics,0,1748,0)
 box(comb,m.titanium,[92,0,0],[209,34,41],4)
 rod(comb,m.alloy,[189,0,0],[302,0,205],16)
 rod(comb,m.dark,[302,0,205],[386,0,262],12)
 box(comb,m.alloy,[425,0,264],[96,12,14],3)
 for(let i=0;i<12;i++){
   const x=384+i*7.6
   cyl(comb,m.alloy,[x,0,265],1.4,58);ball(comb,m.white,[x,30,265],3,10)
 }
 const supply=cable(scene,m.filament,1.7,18)
 const fan=Array.from({length:19},(_,i)=>cable(scene,i%2?m.fiber:m.filament,.56,22,5))
 batch(mast);batch(optics);batch(comb)
 const clear=group(scene,-596,0,-130)
 cyl(clear,m.alloy,[0,1188,0],23,370)
 batch(clear)
 return {carrier,update(s,tip){
   carrier.position.z=s.tray;slider.position.z=.55*s.tray
   shaft.scale.y=1-s.probe/934;shaft.position.y=1501-s.probe/2
   optics.position.y=-s.probe
   const withdrawn=Math.min(1,s.retreat/200)
   comb.scale.x=.52-.27*withdrawn
   const x=-596+425*comb.scale.x
   feed(flexGuides(guidePoints,s.t,s.tension,s.sway))
   supply(flexGuides([[-401,1281,181],[-399,1396-s.probe*.21,164],[x-76,1494-s.probe*.56,158],[x,1748-s.probe,134]],s.t,s.tension,s.sway))
   const retract=Math.min(1,s.retreat/190)
   const active=s.tray===0&&s.orbit===0&&retract<1
   const grip=s.jaw<14&&s.retreat<25
   fan.forEach((fn,i)=>{
      fn.obj.visible=active
      if(!active)return
      const offset=i-9
      const a=[x+offset*4*comb.scale.x,1748-s.probe+offset*2.8,137+i*.22]
      const b=V(grip?[tip[0],tip[1]+offset*.22,tip[2]]:[64,1679+offset*.32,159]).lerp(V(a),retract).toArray()
      const d=V(a).distanceTo(V(b))
      const span=solveSpan(a,b,d+((100-s.tension)**2*.0007+i*.007)*(1-retract),15)
      const amp=(1-retract)*(1-.008*s.tension)*s.sway*.068
      for(let j=1;j<15;j++){
        const t=j/15,env=amp*Math.sin(Math.PI*t)**2
        span[j][1]+=env*Math.sin(s.t*5.4-t*4+i*.35)
        span[j][2]+=env*Math.cos(s.t*4.1-t*5+i*.61)
      }
      fn(span)
   })
   const spin=s.tension*.033+s.t*s.flow*.00083
   reel.rotation.x=spin
   wheels.forEach((o,i)=>o.rotation.z=spin*2.86*(i%2?1:-1))
   fluids.forEach((o,i)=>o.scale.y=.85+s.flow*.002+.013*Math.sin(s.t*2+i*2))
 }}
}

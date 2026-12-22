import files from 'project-assets'
import {bays} from './plant.js'
import {halo} from './film.js'
import {T,V,pi,tau,group,ball,rod,ring,cyl,pipe,box,batch,tag,bolt,stripe,canvasMap,contact} from './parts.js'
import {lit} from './optics.js'
function panel(g,m,x,y,z,width,height,kind,angle){
 const root=group(g,x,y,z,'影像监视器')
 root.rotation.order='YXZ';root.rotation.y=angle;root.rotation.x=-.055;root.rotation.z=(angle>2?-1:1)*Math.sign(-x)*(kind===0||kind===5?-.164:-.083)
 box(root,m.dark,[0,0,0],[width+22,height+22,29],9)
 box(root,m.seal,[0,0,12],[width+9,height+10,12],6)
 box(root,m.ice,[width*.42,-height*.5-5,19],[12,2,1])
 cyl(root,m.gun,[0,0,-24],42,46,'z')
 rod(root,m.gun,[0,0,-41],[0,-112,-87],12)
 const macro=kind===0||kind===5
 const texture=macro?new T.TextureLoader().load(files[kind?'monitorR':'monitorL']):canvasMap(640,350,()=>{})
 texture.colorSpace=T.SRGBColorSpace;texture.anisotropy=8
 const ctx=macro?null:texture.image.getContext('2d')
 const mat=lit(0xffffff,macro?.81:.93);mat.map=texture
 tag(root,mat,[0,0,19.5],width,height)
 for(const sign of [-1,1]){
    box(root,m.gun,[sign*(width/2+14),0,0],[5,height+12,26],2)
    for(let k=-1;k<2;k++)bolt(root,m,[sign*(width/2+6),k*(height*.47),16],2)
 }
 batch(root)
 if(macro)return ()=>{}
 return s=>{
   const c=ctx
   c.fillStyle='#07151f';c.fillRect(0,0,640,350)
   c.lineWidth=1;c.strokeStyle='#234052';c.beginPath()
   for(let k=0;k<24;k++){c.moveTo(k*28,52);c.lineTo(k*28,328);c.moveTo(0,48+k*20);c.lineTo(640,48+k*20)}c.stroke()
   c.font='bold 17px Consolas';c.fillStyle='#95b4ca'
   c.fillText(['FIBER   /   MACRO 01','TENSION   /   04','DRIVE    /    AXIS','RETURN   /   02','FLOW     /   03','OPTICAL   /   08'][kind],22,30)
   c.fillStyle='#63d6ff';c.fillText('BL-01      •',493,30)
   {
     for(let j=0;j<3;j++){
       c.strokeStyle=['#82c9ec','#547fac','#77c6d2'][j];c.lineWidth=2.8;c.beginPath()
       for(let i=0;i<490;i++){
         const v=i/51-s.t*(kind+2)*.6+j*4
         c.lineTo(i+21,106+j*92+Math.sin(v)*8+Math.sin(v*5.1)*6+Math.sin(3.13*v)*Math.sin(v*16.2)*17*Math.sin(v)**6)
       }
       c.stroke();c.font='24px Consolas';c.fillStyle='#abcbde';c.fillText([s.flow.toFixed(1),s.tension.toFixed(1),Math.round(s.retreat)][j],530,113+j*92)
     }
   }
   texture.needsUpdate=true
 }
}
export function lab(scene,m){
 const front=group(scene),rear=group(scene),ceiling=group(scene),left=group(scene),right=group(scene)
 front.userData.wall=p=>p.z<2560;rear.userData.wall=p=>p.z>-2010
 left.userData.wall=p=>p.x>-1830;right.userData.wall=p=>p.x<1830
 ceiling.userData.wall=p=>p.y<2820
 bays([[rear,0,-5900,0,13],[left,-1981,202,pi/2,8],[right,1981,202,-pi/2,8],[front,0,2662,pi,7]],m)
 const g=group(scene,0,0,0,'B4-01 / 地下组装室'),screens=[],bars=[]
 for(let i=-7;i<7;i++)for(let j=-10;j<=4;j++)
   box(g,m.floor,[i*540+270,-10,j*610+200],[538,20,608],1)
 box(ceiling,m.wall,[0,3070,0],[4200,120,5600])
 // The rear glazing looks onto a shared service aisle beyond the room.
 const rearGlass=new T.MeshPhysicalMaterial({color:0x243740,metalness:.17,roughness:.19,clearcoat:1,transparent:true,opacity:.088,depthWrite:false})
 for(let i=-3;i<=3;i++){
   tag(rear,rearGlass,[i*570,1490,-2128],570,2975)
   box(rear,m.dark,[i*570+285,1490,-2128],[19,3000,28])
   box(rear,m.alloy,[i*570+279,1490,-2112],[3,3000,3])
 }
 const aisle=group(rear,0,0,-4080)
 for(let i=-5;i<=5;i++){
    const x=i*590
    box(aisle,m.seal,[x,1390,0],[577,2780,138])
    for(const k of [-1,1])box(aisle,m.gun,[x+270*k,1365,85],[13,2730,21])
    for(let j=0;j<9;j++){
      const z=103+8*Math.cos(i*7+j)
      const active=(i*7+j+37)%5
      box(aisle,active?m.pane:m.gun,[x,290+j*254,z],[469,220,26],6)
      if(!active)box(aisle,m.ice,[x-116,396+j*254,z+17],[122,4,3])
      if(j<3)box(aisle,m.light,[x+232,290+j*254,z+26],[11,199,7])
    }
 }
 for(const j of [0,4,6]){
    const x=-1590+j*550
    box(aisle,m.gun,[x,2700,1226],[526,45,829],11)
    for(const u of [-1,1])box(aisle,m.light,[x+u*117,2672,1226],[216,9,757])
 }
 batch(aisle)
 for(let i=-4;i<=4;i++){
   box(rear,m.wall,[i*457,1490,-6090],[453,3100,96],3)
   box(rear,m.gun,[i*457,201,-6000],[454,402,64],4)
   for(let j=0;j<17;j++)box(rear,m.seal,[i*457,40+j*20,-5964],[384,9,8])
   for(const y of [460,2570])box(rear,m.dark,[i*457,y,-6020],[453,36,28])
 }
 const wallMark=canvasMap(1024,256,c=>{
  c.fillStyle='#91a4b6';c.font='500 105px Arial';c.fillText('B4    /    01',10,118)
  c.font='46px Microsoft YaHei';c.fillText('數 字 生 命 研 究 所',15,208)
 })
 const text=lit(0xbbc9d1);text.map=wallMark;text.transparent=true;text.opacity=.16
 tag(rear,text,[-1320,2030,-2136],1030,257)
 const emblem=m.logo.clone();emblem.opacity=.11
 tag(rear,emblem,[1590,2520,-2136],186,113)
 for(const s of [-1,1]){
   const x=s*2025,side=s<0?left:right
   for(let i=-3;i<=4;i++){
     const z=620*i
     box(side,m.pane,[x,1510,z],[68,2990,612],2)
     box(side,m.gun,[x-s*45,1500,z-310],[60,3000,45],3)
     box(side,m.titanium,[x-s*77,1500,z-310],[4,2700,6])
     for(const y of [184,2310,2890])box(side,m.dark,[x-s*76,y,z],[50,48,624],4)
     if(i%2===0)box(side,m.light,[x-s*43,1540,z+78],[4,1180,4])
     box(side,m.seal,[x-s*42,2930,z],[220,230,560],7)
   }
   for(let j=-1;j<=1;j++){
     if(j===0)box(front,m.pane,[s*660,1480,2750],[1315,2900,90])
     box(front,m.gun,[s*(1360+j*380),1480,2660],[30,2950,100])
   }
   for(const y of [80,2960])box(g,m.titanium,[s*1780,y,120],[42,46,4760])
   for(let i=-2;i<=2;i++){
    box(ceiling,m.dark,[0,2980,i*1000],[3740,75,126],6)
    box(ceiling,m.light,[s*1250,2938,i*1000],[1050,6,49])
   }
   box(ceiling,m.light,[s*1750,2940,0],[32,5,4640])
   // Swing-mounted instruments sit outside the orbital race.
   const x0=s>0?1368:-1010
   cyl(g,m.dark,[x0,880,-189],19,1750);cyl(g,m.gun,[x0,35,-189],104,54)
   for(let j=0;j<3;j++){
    const x1=x0+(j===2?s*311:0),y=[1796,1506,1225][j],z=s>0?48:27
    screens.push(panel(g,m,x1,y,z,j===0?377:282,j===0?294:202,s>0?[5,4,3][j]:j,-s*.53))
    rod(g,m.alloy,[x0,y,-189],[x1,y,z-24],15)
    cyl(g,m.dark,[x0,y,-189],29,69)
   }
   for(const [j,[X,y,z,l]] of (s<0?[[1291,1690,103,498],[502,1664,-1551,306],[74,1965,-1112,189],[1560,1829,2103,320]]:[[1508,1954,310,751],[1452,1718,-611,371],[1078,1545,-1470,241],[1838,1820,158,729],[1565,2130,-1665,266],[1238,1935,-1636,311]]).entries()){
     const x=X*s
     if(s<0&&(j===1||j===2)){
       // Suspend rear bay lights from the header. The aisle stays unobstructed.
       cyl(g,m.gun,[x,(y+3000)/2,z],8,3000-y)
       cyl(g,m.titanium,[x,y+l*.55,z],14,31)
     }else{
       contact(g,[x,2,z],330,310)
       cyl(g,m.dark,[x,17,z],86,34);cyl(g,m.titanium,[x,40,z],54,16)
       cyl(g,m.gun,[x,y/2,z],11,y)
       cyl(g,m.titanium,[x,y-l*.55,z],17,57)
     }
     cyl(g,m.dark,[x,y,z-8],14,l+47)
     const light=lit(0xe6f5ff,4.1)
     cyl(g,light,[x,y,z+11],10.5,l);cyl(g,m.lampGlass,[x,y,z+11],13,l+1);bars.push(light);halo(g,x,y,z+30,205,l*1.9,0xb8dcff,.23)
     for(const d of [-1,1])cyl(g,m.alloy,[x,y+d*l/2,z+5],22,15)
   }
   for(let j=0;j<2;j++){
     const rack=group(g,s*1240,0,-1510-j*375)
     box(rack,m.gun,[0,857,0],[923,65,340],13)
     for(const u of [-1,1])box(rack,m.dark,[u*397,434,0],[42,849,329],6)
     for(let k=0;k<6;k++){
       cyl(rack,j?m.fabric:m.alloy,[k*116-299,986,0],43,182)
       cyl(rack,m.dark,[k*116-299,1093,0],26,48)
       ring(rack,m.gun,[k*116-299,916,0],44,2,'y')
     }
     batch(rack)
   }
 }
 // A real inspection station in the foreground with its own swing arm.
 // Lights are fixed to the room perimeter, outside the tooling envelope.
 for(const [host,x,y,z] of [[front,398,1800,2530],[right,1750,1980,1598],[front,1498,1950,2520]]){
   cyl(host,m.gun,[x,y/2,z],9,y);cyl(host,m.gun,[x,19,z],71,38)
   cyl(host,lit(0xecf4ff,2.8),[x,y,z],12,263)
   halo(host,x,y,z-8,133,463,0xbad0ff,.25)
 }
 const auxiliary=group(scene,-1510,0,1075,'操作员复核台')
 box(auxiliary,m.gun,[0,813,0],[568,92,532],28)
 box(auxiliary,m.titanium,[0,863,0],[516,20,500],8)
 cyl(auxiliary,m.gun,[0,414,0],85,799)
 box(auxiliary,m.dark,[0,18,0],[380,36,370],12)
 cyl(auxiliary,m.dark,[0,1180,0],32,615)
 screens.push(panel(auxiliary,m,0,1371,54,353,365,2,.24))
 rod(auxiliary,m.gun,[0,1450,0],[-38,1805,89],40)
 rod(auxiliary,m.dark,[-38,1805,89],[142,1920,85],47)
 const lamp=group(auxiliary,165,1907,85)
 lamp.rotation.z=-.36
 box(lamp,m.dark,[0,0,0],[178,123,112],39)
 box(lamp,lit(0xffdfc0,2.8),[0,-22,58],[132,22,9],4)
 halo(lamp,0,-23,65,268,129,0xffb38d,.34)
 for(let i=0;i<5;i++)cyl(auxiliary,m.alloy,[130,925,65*i-142],28,103)
 batch(auxiliary)
 // Two-sided displays on swivel mounts. Reverse consoles share the same stands.
 for(const s of [-1,1]){
    const x=s>0?1211:-1045,z=s>0?-99:-42
    for(let j=0;j<2;j++){
       const y=1796-j*290
       screens.push(panel(g,m,x,y,z,j?265:339,j?194:261,s>0?j+2:j,pi-s*.64))
       rod(g,m.gun,[s>0?1368:-1010,y,-189],[x,y,z+21],13)
    }
 }
 const remote=group(scene,886,0,-1570,'后场检测')
 cyl(remote,m.gun,[0,960,0],19,1920)
 screens.push(panel(remote,m,0,1818,12,243,298,4,-.42))
 screens.push(panel(remote,m,0,1560,9,345,282,2,-.33))
 batch(remote)
 for(const piece of [g,front,rear,left,right,ceiling])batch(piece)
 ceiling.traverse(o=>o.castShadow=false)
 const drone=group(scene,-1060,2160,376,'辅助照明')
 box(drone,m.white,[0,0,0],[137,57,112],21);box(drone,m.dark,[0,-26,0],[124,32,95],12)
 // Twin-axis underbody inspection flightLamp, vented rotors and cold running lights.
 const flightLamp=group(drone,0,-56,1)
 const running=lit(0x76d9ff,3.2),beam=lit(0xe6f5ff,6.8)
 for(const sign of [-1,1]){
   box(drone,m.dark,[sign*64,-40,0],[12,50,57],5)
   cyl(drone,m.alloy,[sign*71,-53,0],16,5,'x')
   cyl(drone,running,[sign*74,-53,0],8,3,'x')
   box(drone,running,[sign*42,3,57],[34,4,4],1)
 }
 cyl(drone,m.dark,[0,1,58],13,9,'z')
 cyl(drone,m.ice,[0,1,63],9,2,'z')
 box(flightLamp,m.white,[0,0,0],[119,37,91],9)
 box(flightLamp,m.dark,[0,-15,0],[110,18,82],6)
 for(const x of [-34,0,34])box(flightLamp,beam,[x,-25,0],[29,7,68],3)
 batch(flightLamp)
 const fans=[]
 for(const u of [-1,1])for(const w of [-1,1]){
   const x=u*99,z=w*81
   rod(drone,m.gun,[u*35,0,w*39],[x,18,z],9)
   for(const y of [12,29])ring(drone,m.white,[x,y,z],58,4,'y')
   ring(drone,m.dark,[x,21,z],59,7,'y')
   ring(drone,running,[x,20,z],66,1.65,'y')
   cyl(drone,m.white,[x,35,z],12,6)
   for(let j=0;j<4;j++)rod(drone,m.dark,[x,12,z],[x+58*Math.sin(j*pi/2),12,z+58*Math.cos(j*pi/2)],2)
   cyl(drone,m.dark,[x,20,z],13,28)
   const hub=group(drone,x,24,z);fans.push(hub)
   for(let j=0;j<3;j++)box(hub,m.gun,[0,0,0],[101,2,10],1).rotation.y=j*pi/3
   batch(hub)
 }
 batch(drone)
 const spot=new T.SpotLight(0xd1edff,380000,1820,.58,.78,1.95)
 halo(flightLamp,0,-30,6,270,152,0xbdebff,.6);flightLamp.add(spot);spot.target.position.set(-145,1380,88);scene.add(spot.target)
 drone.scale.setScalar(1.16)
 let prev=-1,park=0
 return s=>{
   if(Math.abs(s.t-prev)>.12){screens.forEach(f=>f(s));prev=s.t}
   drone.position.set(-644+Math.sin(s.t*.48)*74,1885+Math.sin(s.t*1.49)*20,466+Math.cos(s.t*.55)*53)
   park+=((s.dance?1:0)-park)*(1-Math.exp(-4*Math.max(0,Math.min(.1,s.t-(drone.userData.last??s.t)))))
   drone.userData.last=s.t
   drone.position.x-=220*park;drone.position.z-=624*park
   flightLamp.rotation.z=.44+.06*Math.sin(s.t*1.7)
   drone.rotation.x=.092+.035*Math.sin(s.t*.94)
   drone.rotation.y=.51+.16*Math.cos(s.t*.8)
   drone.rotation.z=.14+Math.sin(s.t)*.023
   fans.forEach((v,i)=>v.rotation.y=(i%2?1:-1)*s.t*27)
   drone.visible=spot.visible=s.drone!==false
   bars.forEach(v=>v.color.setHex(0xeaf6ff).multiplyScalar(s.light*.030));spot.intensity=s.light*12800
 }
}

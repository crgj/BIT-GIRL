import {fitTorso} from './silhouette.js'
import {makeHand} from './hand.js'
import {T,V,pi,tau,group,ball,rod,ring,cyl,mesh,pipe,batch,tag,box,surface} from './parts.js'
import {rad} from './motion.js'
import {cable,band} from './flex.js'
import {makeHead} from './head.js'
import cad from '../assets/elbow.json' with {type:'json'}

function elbowCAD(joint,rotor,m){
 for(const [key,[moves,positions,faces]] of Object.entries(cad)){
   const geo=new T.BufferGeometry()
   geo.setAttribute('position',new T.Float32BufferAttribute(positions,3));geo.setIndex(faces);geo.computeVertexNormals()
   const coords=[]
   for(let i=0;i<positions.length;i+=3)coords.push((positions[i]+positions[i+2]*.27)/130,(positions[i+1]+positions[i+2]*.6)/88)
   geo.setAttribute('uv',new T.Float32BufferAttribute(coords,2))
   const obj=mesh(moves?rotor:joint,geo,key.startsWith('cheek')?m.white:m.carbon)
   obj.quaternion.setFromRotationMatrix(new T.Matrix4().makeBasis(V([0,-1,0]),V([0,0,1]),V([-1,0,0])))
 }
}
function makeArm(g,s,m){
 const shoulder=group(g,173*s,1759,s*6-22,'肩轴'),elbow=group(shoulder,0,-268,0,'肘关节')
 const fore=group(elbow,0,0,0,'前臂'),hand=group(fore,0,-224,0,'灵巧手')
 ball(shoulder,m.carbon,[0,0,0],[52,56,58],32)
 ring(shoulder,m.ink,[0,0,0],49,3,'x')
 // Moulded wishbones carry the shoulder race and tendon guide.
 for(const z of [-1,1]){
   const path=[[-40,38,26],[-26,46,31],[0,47,39],[30,34,38],[43,6,36],[37,-27,35],[17,-53,29],[2,-80,24]]
   const c=new T.CatmullRomCurve3(path.map(([x,y,d])=>V([x*s,y,d*z])))
   mesh(shoulder,new T.TubeGeometry(c,52,5.55,12),m.nylon)
   for(let j=0;j<10;j++){
     const p=c.getPointAt(.06+j*.093)
     cyl(shoulder,m.ink,[p.x,p.y,p.z+5.2*z],1.53,1.25,'z',1.53,10)
     cyl(shoulder,m.white,[p.x,p.y,p.z+6*z],.72,.6,'z',.72,8)
   }
 }
 for(const [x,r,w,mat] of [[47,26,9,m.dark],[51,23,7,m.hinge],[55,17,4,m.carbon]]){
    cyl(shoulder,mat,[x*s,-5,-2],r,w,'x')
 }
 for(let j=0;j<6;j++){
    const a=pi*j/3
    cyl(shoulder,m.ink,[s*55,-5+20*Math.sin(a),-2+20*Math.cos(a)],1.2,2.2,'x')
 }
 function cuff(parent,y,r){
   cyl(parent,m.nylon,[0,y,0],r,11,'y',r+.4)
   for(let j=0;j<9;j++){
     const theta=j*tau/9
     rod(parent,m.ink,[r*Math.sin(theta),y,r*Math.cos(theta)],[(r+1.5)*Math.sin(theta),y,(r+1.5)*Math.cos(theta)],1.5,1.38,9)
   }
 }
 cuff(shoulder,-144,33)
 cuff(fore,-94,31)
 cuff(fore,-170,22)
 for(const z of [-22,16,37]){
   const r=Math.sqrt(1-(z/59)**2)
   pipe(shoulder,m.nylon,[[s*44*r,-46,z],[s*55*r,-4,z],[s*38*r,36,z],[0,57*r,z],[-s*58,45,z+7]],6.2)
 }
 pipe(shoulder,m.white,[[s*44,9,-41],[s*39,34,-12],[s*33,37,26],[s*24,32,47],[-s*39,33,40]],4)
 // Thin surface printing on the front and back of the carbon shoulder.
 for(const z of [1,-1])tag(shoulder,m.shoulder,[s*18,11,z*58.4],50,10.9,[-.1,z===1?s*.344:pi-s*.344,-s*.06])
 rod(shoulder,m.carbon,[0,-20,0],[0,-182,0],23,15)
 for(const v of [-1,1]){
   rod(shoulder,m.nylon,[v*18,-64,9],[v*13,-219,12],8,4)
   rod(fore,m.carbon,[v*14,-38,0],[v*9,-206,0],12,7.3)
   for(const [y,r] of [[-48,27],[-85,25],[-183,19],[-206,18]])ring(fore,m.nylon,[0,y,0],r,2.6,'y')
   pipe(fore,m.blue,[[v*12,-9,7],[v*21,-53,11],[v*15,-140,12],[v*7,-208,14]],2.7)
   band(fore,m,[[v*7,-27,15,.45],[v*19,-75,20],[v*13,-142,16],[v*3,-206,15,.3]],10,[1,0,0],6)
   band(shoulder,m,[[v*40,-1,16,.45],[v*31,-58,23],[v*26,-140,20],[v*19,-217,5,.35]],14,[1,0,0],6)
 }
 for(const y of [-65,-202])ring(shoulder,m.nylon,[0,y,0],y===-202?22:30,3,'y')
 for(const v of [-1,1]){
   const x=v*22
   pipe(fore,m.nylon,[[x,-2,-9],[v*31,-29,-6],[v*32,-61,2],[x,-108,16],[v*13,-158,14],[v*12,-202,11]],5.1,10)
   pipe(fore,m.nylon,[[x,-2,-10],[v*23,-18,-25],[v*16,-60,-27],[v*14,-102,-19],[v*11,-168,-13],[v*9,-202,-10]],4.1,10)
   pipe(fore,m.tubing,[[v*12,-9,7],[v*21,-53,11],[v*15,-140,12],[v*7,-208,14]],4.8,9)
   pipe(shoulder,m.tubing,[[x,-33,16],[v*23,-91,21],[v*20,-163,17],[x,-228,8]],5.4)
   band(shoulder,m,[[v*38,-14,34,.3],[v*22,-57,35],[-v*8,-121,32],[-v*17,-163,25],[v*7,-209,22,.59]],15,[.8,.4,0],10)
   for(const [r,d,w,mat] of [[21,21,5,m.hinge],[15,23,3,m.dark],[12.4,25,4,m.ink],[9,27,3,m.carbon],[4,29,2,m.dark]]){
      cyl(elbow,mat,[v*d,0,0],r,w,'x')
   }
   for(let j=0;j<7;j++){
     const a=j*2*pi/7
     cyl(elbow,m.ink,[v*24,17.6*Math.sin(a),17.6*Math.cos(a)],1.18,2,'x')
   }
   for(let j=0;j<6;j++){
     const a=j*4.31
     pipe(shoulder,m.filament,[[v*50,12,-12+j*4],[v*(61+4*Math.sin(a)),-67,9+j*2],[v*(45+4*Math.sin(a*2)),-107,5+j*4],[v*31,-150,4+j*3]],.24,4,22)
   }
 }
 elbowCAD(elbow,fore,m)
 const tendons=[-1,1].map(v=>[v,cable(elbow,m.fiber,1.1,26)])
 const hoses=[-1,1].map(v=>[v,cable(elbow,m.blue,3,28)])
 const cords=Array.from({length:7},()=>cable(elbow,m.fiber,.89,23))
 cyl(fore,m.carbon,[0,-210,0],15.4,26)
 cyl(fore,m.nylon,[0,-202,0],19,14)
 for(let i=0;i<8;i++){
   const a=pi*i/4
   rod(fore,m.ink,[17*Math.sin(a),-201,17*Math.cos(a)],[19.7*Math.sin(a),-201,19.7*Math.cos(a)],1.3)
 }
 hand.scale.set(1.16,1.19,1.17)
 fore.scale.y=s>0?1.069:1.017
 const fingers=makeHand(hand,s,m)
 for(const v of [-1,1]){
   band(shoulder,m,[[v*22,-40,39,.32],[v*31,-85,27],[v*9,-145,29],[v*17,-218,14,.22]],13,[1,0,0],7)
   band(fore,m,[[v*27,-35,8,.3],[v*24,-99,8],[v*12,-163,16],[v*7,-208,17,.25]],10,[1,0,0],7)
   pipe(fore,m.nylon,[[v*27,-31,0],[v*27,-104,1],[v*18,-176,1],[v*12,-209,0]],3)
   const returnLine=[[v*18,-12,-18],[v*24,-57,-17],[v*18,-119,-14],[v*10,-196,-12]]
   pipe(fore,m.blue,returnLine,3.7)
   pipe(fore,m.tubing,returnLine,5.6)
   const feed=[[v*29,-36,-21],[v*33,-77,-14],[v*29,-133,-13],[v*24,-187,-10],[v*19,-229,-1]]
   pipe(shoulder,m.blue,feed,3.78);pipe(shoulder,m.tubing,feed,5.4)
   band(fore,m,[[v*19,-29,-17,.48],[v*24,-67,-10],[v*17,-120,8],[-v*6,-189,17,.42]],13,[.84,0,.5],7)
   band(shoulder,m,[[v*36,-17,-30,.45],[v*29,-69,-28],[v*29,-122,-16],[v*19,-221,-6,.26]],17,[.43,0,1],7)
   pipe(shoulder,m.nylon,[[v*36,-17,-24],[v*36,-87,2],[v*24,-131,24],[v*17,-190,19]],4)
   for(const y of [-85,-131,-181])cyl(shoulder,m.nylon,[v*22,y,16],5.7,9)
 }
 batch(shoulder);batch(elbow);batch(fore);batch(hand)
 return st=>{
   const a=st.elbow*rad
   shoulder.rotation.z=s*((s<0?.214:.185)+st.spread*rad)
   shoulder.rotation.x=s>0?.095:.102
   fore.rotation.x=-a
   fingers(st)
   const rotate=p=>V(p).applyQuaternion(fore.quaternion).toArray()
   for(const [v,fn] of tendons){
    const pts=[[-v*7,125,v*18.5]]
    for(let j=0;j<=13;j++){
      const b=(v*90+(st.elbow-v*135)*j/13)*rad
      pts.push([-v*7,-18.5*Math.cos(b),18.5*Math.sin(b)])
    }
    fn(pts)
   }
   for(const [v,fn] of hoses)fn([[25*v,210,17],[21*v,108,14],[27*v,35,6],[29*v,0,0],rotate([25*v,-33,3]),rotate([21*v,-53,11])])
   cords.forEach((fn,i)=>{const x=i*1.6-5;fn([[x*2,124,-20],[x*1.3,41,-22],[x,2,-25],rotate([x,-28,-24]),rotate([x,-97,-19])])})
 }
}
export function buildRobot(parent,m){
 const base=group(parent,0,0,0,'白翎 BL-01'),shell=group(base),muscles=group(base),layers=[shell,muscles]
 const arms=[-1,1].map(s=>makeArm(base,s,m))
 const head=makeHead(base,m)
 // Segmented rear cable covers, above the textile layer.
 for(let j=0;j<23;j++){
    const y=1325+j*25,z=-103+14*Math.sin((j-1)*.38)
    const r=y>1775?15:y<1450?22:23
    const link=group(base,0,y,z)
    if(y>1775)link.position.z=-48
    box(link,m.carbon,[0,0,3],[r*2.1,21,29],6)
    for(const side of [-1,1]){
       cyl(link,m.seal,[side*r*.8,0,-10],5.5,6,'z')
       cyl(link,m.ink,[side*r*.8,0,-14],2.6,2,'z')
       rod(link,m.carbon,[side*r*.73,4,17],[side*r,0,58],7)
    }
    link.updateMatrix()
    for(const part of [...link.children]){part.applyMatrix4(link.matrix);base.add(part)}
    base.remove(link)
 }
 base.rotation.y=22*rad
 // Posterior vertebral stack, carbon chassis and closed lower cradle.
 for(let i=0;i<27;i++){
   const y=1340+22*i,r=y<1540?31:y<1770?38:23,z=-35+14*Math.sin(i*.32)
   cyl(base,m.carbon,[0,y,z],r,17,'y',r*.89)
   cyl(base,m.ink,[0,y+10,z],r*.76,6)
   if(i%2===0)ring(base,m.nylon,[0,y,z],r,1.6,'y')
 }
 pipe(base,m.carbon,[[0,1370,48],[0,1478,46],[0,1600,62],[0,1708,94],[0,1775,65]],14)
 for(let y=1430;y<=1750;y+=48)ball(shell,m.nylon,[0,y,y<1550?55:62+(y-1550)*.15],[19,16,11])
 ball(base,m.carbon,[0,1354,0],[129,76,86],40)
 // A continuous molded bottom, relieved around the two carbon trunnions.
 const cradle=(t,u)=>{
   const a=t*tau,c=Math.cos(a),l=Math.sin(a)
   const f=Math.cos(u*1.545),r=1+.065*Math.sin(u*pi)
   return [146*f*l*r,1365-103*Math.sin(u*1.545)-49*l*l*f*f+12*c*f,(c*101+4)*f*r]
 }
 surface(shell,m.hinge,80,28,cradle)
 pipe(shell,m.white,Array.from({length:81},(_,i)=>cradle(i/80,0)),4,10,120)
 for(let j=0;j<10;j++){
   const y=1795+j*11
   cyl(base,m.carbon,[0,y,10],32-j*.42,9,'y',33-j*.42)
   ring(base,m.seal,[0,y+5,10],30-j*.42,1.4,'y')
 }
 pipe(shell,m.nylon,[[-135,1365,37],[-104,1322,60],[-42,1296,65],[0,1288,60],[42,1296,65],[104,1322,60],[135,1365,37]],9)
 // The breastbone rail carries the tendon terminations.
 for(const y of [1640,1684,1712,1757]){
   const z=y===1757?80:111
   rod(base,m.carbon,[0,y,64],[0,y,z],10)
   cyl(shell,m.white,[0,y,z],10,9,'z')
   cyl(shell,m.carbon,[0,y,z+6],5,5,'z')
 }
 for(let j=0;j<5;j++){
   const y=1796+j*21
   cyl(base,m.ink,[0,y,-10],31-j*.6,17,'y',28-j*.6)
   ring(base,m.carbon,[0,y+8,-10],29-j*.6,2.4,'y')
 }
 const neck=[],clav=[]
 cyl(base,m.knit,[0,1844,-10],25,97)
 pipe(shell,m.nylon,[[0,1743,85],[0,1716,113],[0,1684,126],[0,1646,118],[0,1614,89]],5)
 for(const y of [1675,1684,1693]){
   rod(shell,m.white,[-14,y,124],[14,y,124],4.3)
   for(const side of [-1,1])cyl(shell,m.carbon,[side*11,y,128],2.5,3,'z')
 }
 for(const s of [-1,1]){
   const side=pts=>pts.map(([x,...rest])=>[s*x,...rest])
   const route=(g,mat,pts,r)=>pipe(g,mat,side(pts),r)
   const fan=(pts,w,dir=[1,0,0],count=10)=>band(muscles,m,side(pts),w,[dir[0]*s,dir[1],dir[2]],count)
   ball(base,m.carbon,[s*108,1365,14],[51,60,69],32)
   ring(shell,m.nylon,[s*118,1366,0],54,6,'x')
   route(shell,m.nylon,[[6,1402,68],[70,1423,69],[134,1411,39],[146,1371,8],[126,1324,-22],[35,1296,-38]],9)
   for(let i=0;i<7;i++){
     const y=1733-i*26,w=[132,149,152,145,135,121,104][i]
     route(base,m.carbon,[[8,y,-41],[w*.65,y+4,-80],[w,y-7,-22],[w*.98,y-20,32],[w*.57,y-27,88-i*3],[7,y-12,90-i*4]],7)
     route(shell,m.nylon,[[w*.7,y,-74],[w+5,y-12,-12],[w*.92,y-21,55],[w*.57,y-22,93-i*3],[9,y-10,94-i*4]],4.5)
   }
   for(const z of [-1,1]){
    route(base,m.carbon,[[7,1763,38*z],[66,1765,55*z],[138,1754,24*z],[183,1731,5*z]],13)
    route(shell,m.nylon,[[4,1771,64*z],[66,1778,68*z],[143,1783,22*z],[185,1755,2*z]],8)
    route(base,m.carbon,[[97,1379,15*z],[68,1470,43*z],[99,1550,37*z],[124,1642,10*z]],11)
    route(shell,m.nylon,[[114,1404,43*z],[76,1475,47*z],[94,1546,57*z],[123,1620,55*z]],5.7)
    route(base,m.blue,[[35,1324,58*z],[88,1376,60*z],[64,1466,59*z],[77,1540,68*z],[113,1604,52*z],[106,1701,74*z],[62,1773,45*z]],3.7)
    fan([[10,1295,64*z,.36],[61,1364,91*z],[109,1426,55*z],[90,1537,66*z,.48],[136,1654,64*z,.3]],18,[.8,-.25,0])
    fan([[122,1417,42*z,.4],[70,1394,92*z],[21,1320,88*z,.57],[6,1291,59*z,.22]],14)
   }
   fan([[145,1776,25,.41],[96,1751,90],[28,1706,124],[7,1687,123,.42]],21,[.28,1,0])
   fan([[165,1732,52,.3],[121,1707,94],[74,1692,123],[14,1681,122,.34]],26,[0,1,0],13)
   fan([[145,1653,55,.5],[103,1627,100],[64,1645,123],[14,1685,121,.28]],29,[.4,1,0],13)
   fan([[143,1736,65,.34],[104,1696,117],[65,1661,130],[18,1626,120],[8,1570,99,.29]],18,[.85,-.54,0],12)
   fan([[126,1605,70,.23],[105,1532,72],[39,1431,94],[16,1311,85,.35]],17)
   fan([[0,1757,72,.38],[62,1762,81],[145,1767,58,.28]],10,[0,1,0],7)
   fan([[59,1773,-52,.45],[62,1722,-110],[97,1688,-100],[144,1656,-43,.4]],19,[.3,.9,0],12)
   fan([[124,1751,-66,.4],[66,1702,-105],[48,1654,-106],[118,1580,-65,.5]],18,[.4,.9,0],10)
   fan([[111,1622,-49,.48],[81,1579,-80],[43,1453,-82],[65,1389,-96],[118,1342,-54,.41]],20,[1,.3,0],11)
   fan([[145,1382,-10,.5],[132,1402,-52],[72,1375,-87],[10,1338,-72,.53]],21,[.28,1,0],12)
   route(shell,m.nylon,[[147,1370,-14],[132,1320,-54],[95,1299,-72],[34,1296,-76],[11,1306,-61]],8)
   fan([[17,1780,-58,.5],[101,1744,-94],[149,1712,-63,.32]],22,[0,1,0])
   fan([[165,1764,-42,.48],[75,1698,-95],[-44,1603,-103],[-93,1468,-64,.28]],19,[.7,-.8,0])
   fan([[121,1744,-76,.3],[71,1645,-105],[29,1450,-79],[90,1377,-76,.3]],23)
   for(let i=0;i<4;i++){
    route(base,i===0?m.blue:m.silk,[[25+i*4,1772,15],[50+i*3,1650,48],[26+i*7,1508,43],[40+i*7,1390,60]],i?1.6:3)
   }
   fan([[9,1680,121,.3],[35,1641,124],[44,1586,103],[19,1512,86],[8,1429,76,.25]],17,[1,0,0],9)
   fan([[23,1757,84,.4],[87,1737,107],[134,1712,81],[169,1696,46,.29]],19,[.4,1,0],11)
   fan([[11,1684,122,.62],[53,1676,124],[110,1656,99],[157,1643,47,.31]],21,[0,1,0],12)
   fan([[9,1746,81,.46],[58,1722,115],[113,1699,110],[146,1678,78,.52]],12,[0,1,0],7)
   fan([[134,1643,61,.3],[108,1590,81],[39,1532,94],[-57,1469,86],[-107,1421,69,.21]],10,[1,-.3,0],9)
   fan([[56,1577,94,.36],[42,1502,87],[56,1415,98],[23,1332,90,.36]],16,[1,0,0])
   fan([[138,1375,55,.34],[104,1335,84],[56,1302,83],[5,1293,66,.35]],17,[0,1,0],8)
   for(let i=0;i<14;i++){
       const phase=i*21.73
       route(muscles,i%3?m.fiber:m.silk,[[47+Math.sin(i*2)*3,1895,-37],[52+3*Math.sin(phase),1852,-44],[56+3*Math.sin(i*3),1818,-64],[86+i,1791,-55+i],[118,1774,-36]],i%5?.63:.29)
       route(muscles,m.silk,[[121,1743,-8],[194+5*Math.sin(phase),1736,19],[230+12*Math.cos(phase),1640,11+i],[214+i*.8,1540,-22+5*Math.sin(i)],[217,1497,-32+i*.25]],.26)
   }
   fan([[138,1705,51,.26],[120,1661,100],[93,1619,110],[46,1580,101],[18,1502,80,.26]],17,[.38,1,0])
   fan([[136,1414,56,.2],[93,1386,97],[56,1340,104],[18,1280,76,.35]],25,[.56,-.75,0],14)
   fan([[125,1642,60,.25],[103,1591,87],[34,1520,98],[-38,1459,87],[-98,1421,63,.2]],21,[.87,-.38,0],12)
   // Crossed anterior tendons terminate in a compact woven fan.
   fan([[164,1747,35,.35],[134,1724,89],[84,1702,118],[37,1686,131],[6,1685,125,.38]],23,[0,1,0],16)
   fan([[152,1671,52,.38],[117,1646,100],[78,1649,126],[34,1668,133],[7,1684,125,.3]],29,[.4,.86,0],17)
   fan([[11,1691,120,.34],[56,1681,135],[111,1670,115],[153,1679,50,.41]],23,[.25,.98,0],16)
   fan([[144,1615,51,.35],[126,1571,79],[86,1518,90],[41,1458,99],[9,1369,107],[6,1297,79,.34]],26,[1,.6,0],16)
   fan([[10,1280,74,.25],[46,1322,102],[68,1402,104],[58,1468,83],[14,1548,104],[5,1627,114,.39]],20,[1,-.18,0],12)
   fan([[91,1594,88,.3],[124,1556,40],[113,1506,11],[120,1438,6],[138,1387,24,.25]],15,[0,.32,1])
   fan([[140,1755,63,.6],[102,1725,106],[72,1697,129],[33,1680,139],[4,1677,139,.16]],31,[.4,1,0],20)
   fan([[144,1666,71,.42],[103,1649,117],[72,1656,136],[31,1670,139],[4,1678,137,.22]],26,[0,1,0],18)
   fan([[144,1632,56,.51],[100,1557,80],[72,1451,82],[38,1343,97],[0,1294,63,.39]],23,[1,0,0],13)
   fan([[18,1683,120,.6],[44,1618,112],[85,1555,90],[106,1459,62],[127,1400,53,.47]],13,[1,.1,0],9)
   fan([[138,1383,40,.6],[108,1329,79],[69,1302,87],[12,1293,67,.42]],21,[.45,-.88,0],11)
   route(shell,m.nylon,[[13,1289,53],[52,1282,49],[107,1299,48],[142,1344,29],[150,1399,-4],[123,1415,-54]],10)
   route(base,m.carbon,[[12,1333,68],[52,1377,79],[73,1411,70],[66,1465,41],[81,1536,33]],12)
   for(let n=0;n<9;n++){
     const c=Math.sin(n*4.63)
     route(muscles,n%3?m.fiber:m.silk,[[140,1760+n,34],[123,1704+c*28,100],[77,1651+c*20,120],[32+n,1598+c*14,100],[19+n*5,1476+c*9,80]],.54)
   }
   route(base,m.blue,[[28,1324,88],[61,1399,94],[72,1502,73],[124,1600,80],[155,1650,59]],3.35)
   for(const j of [0,1,2]){
     route(base,m.white,[[12+j*5,1807,26],[34+j*7,1772,57],[70+j*8,1758,63],[132,1766+j*5,51]],2.2)
   }
   for(let i=0;i<10;i++){
     const j=i-4.5
     route(base,i===2?m.blue:i===6?m.nylon:m.fiber,[[11+j*1.85,1917,23],[16+j*1.72,1871,21],[14+j*2.3,1825,27],[11+j*1.79,1788,55],[39+j*3,1767,77]],i===2?2.65:i===6?3.2:1.02)
     route(base,i%6?m.silk:m.nylon,[[23+j*3,1916,-41],[21+j*2.3,1870,-37],[29+j*3.1,1810,-44],[83+j*3,1770,-64]],i%6?1.35:3.35)
   }
   for(let i=0;i<13;i++){
    const u=i-6,z=i<5?-1:1
    const fluid=i===2||i===11
    const collars=[]
    if(fluid)for(const q of [.5,.68,.8]){
       const o=cyl(base,m.nylon,[0,0,0],8.7,10);o.userData.moving=true
       collars.push([o,q])
    }
    neck.push({s,u,z,collars,wall:fluid?cable(base,m.tubing,6.1):null,fn:cable(base,fluid?m.blue:i===4?m.nylon:m.fiber,fluid?4.47:i===4?4.5:1.55)})
   }
   for(let i=0;i<4;i++)clav.push({s,i,fn:cable(base,i?m.silk:m.blue,i?1.1:2.9)})
 }
 // Close the lower dorsal load path and fair the two side bearings.
 for(const s of [-1,1]){
    for(let j=0;j<4;j++){
       const y=1325+j*22
       pipe(shell,m.nylon,[[s*26,y,-91],[s*69,y-6,-89],[s*116,y+8,-56],[s*146,y+10,3],[s*132,y-4,61]],4.25)
    }
    for(let j=0;j<7;j++){
       const x=s*(24+j*2.7)
       pipe(muscles,m.fiber,[[x,1396,-89],[x*1.7,1454,-91],[x*1.55,1501,-84],[x,1550,-99],[x*1.6,1603,-93],[s*152,1708,-50]],1.4)
    }
 }
 // Paired scapular fans wrap the rear clevis, leaving the vertebrae exposed.
 for(const s of [-1,1]){
   const path=a=>a.map(([x,...q])=>[x*s,...q])
   for(let j=0;j<3;j++){
     band(muscles,m,path([[171,1764-j*7,-51,.27],[139,1772-j*10,-74],[78,1744-j*11,-94],[29,1707-j*12,-113,.33]]),17,[.3*s,1,0],12)
     band(muscles,m,path([[27,1348+j*8,-87,.33],[58,1390+j*7,-95],[86,1461+j*6,-84],[106,1519+j*5,-70],[113,1615,-66,.29]]),14,[s,.3,0],9)
   }
   band(muscles,m,path([[34,1788,-57,.38],[67,1745,-93],[117,1718,-88],[158,1711,-54,.24]]),20,[0,1,0],13)
 }
 const anchor=group(base,0,1679,157)
 rod(anchor,m.carbon,[0,0,-35],[0,0,0],8,6)
 cyl(anchor,m.carbon,[0,0,0],8,10,'z');ring(anchor,m.white,[0,0,4],6,1.1,'z')
 for(const g of [base,muscles,shell])batch(g)
 fitTorso(base,muscles,shell)
 return {base,update(st){
   const pivot=head(st);for(const update of arms)update(st)
   for(const {s,u,z,fn,wall,collars} of neck){
    const dest=V([s*(33+u*1.35),34,z*(22+u*2)]).applyQuaternion(pivot.quaternion).add(pivot.position)
    const mid=V([s*(35+u*1.9),1836,z*(34+u*2.3)])
    const path=[[s*(72+u*6),1787,z*55],[s*(42+u*2.6),1799,z*45],mid.toArray(),mid.clone().lerp(dest,.67).toArray(),dest.toArray()]
    fn(path)
    if(wall){
      wall(path)
      const c=new T.CatmullRomCurve3(path.map(V))
      for(const [o,q] of collars){
        o.position.copy(c.getPoint(q));o.quaternion.setFromUnitVectors(V([0,1,0]),c.getTangent(q))
      }
    }
   }
   for(const {s,i,fn} of clav)fn([[s*135,1777,43+i*3],[s*163,1754,41+i*3],[s*(199+st.spread*.9),1679,23+i*3]])
   layers.forEach((o,i)=>{o.position.z=st.layer*(i?2.55:1.25);o.visible=st.layer<100})
 }}
}

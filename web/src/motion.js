import {Matrix4,Vector3} from 'three'
import poses from '../assets/approach.json' with {type:'json'}
export const rad=Math.PI/180
export const limits={mask:[0,100],bloom:[0,200],grade:[0,130],focus:[0,160],exposure:[40,180],orbit:[0,360],retreat:[0,300],jaw:[0,28],tray:[0,900],turn:[-65,65],nod:[-18,24],elbow:[0,90],spread:[0,26],grasp:[0,92],tension:[0,100],sway:[0,200],flow:[0,150],light:[10,150],probe:[0,490],layer:[0,100],...Object.fromEntries(Array.from({length:6},(_,i)=>['j'+i,[-15,15]]))}
export function state(){
 const p=Object.fromEntries(Object.keys(limits).map(k=>[k,0]))
 Object.assign(p,{bloom:72,grade:100,focus:99,exposure:84,turn:26,nod:5,elbow:20,tension:76,flow:100,sway:100,light:88,jaw:6,grasp:18})
 return {...p,goal:{...p},phase:'对位',auto:false,clock:0,t:0,liquidTime:0}
}
export function joints(s){
 const f=Math.min(60,s.retreat/5),i=Math.min(59,Math.floor(f))
 // Retract along the fixture normal first, then fold the wrist as the trolley
 // leaves the open loading sector. The reverse arc follows the same path.
 const folded=[-.63,-1.23,2.35,-2.66,1.46,-1.53]
 const a=Math.max(0,Math.min(1,s.orbit/40,(360-s.orbit)/40))
 const blend=a*a*(3-2*a)
 return poses[i].map((q,j)=>{
   const linear=q+(poses[i+1][j]-q)*(f-i)
   return linear+(folded[j]-linear)*blend+rad*s['j'+j]
 })
}
export function toolPath(s){
 const m=new Matrix4().makeRotationY((s.orbit-30)*rad)
 m.multiply(new Matrix4().makeTranslation(920,2168,0))
 m.multiply(new Matrix4().makeRotationY(30*rad)).multiply(new Matrix4().makeRotationX(Math.PI/2))
 const point=()=>new Vector3().setFromMatrixPosition(m).toArray()
 const result=[point()], q=joints(s)
 const d=[90.5,0,0,133.3,99.7,99.6],a=[0,-425,-392.2,0,0,0],alpha=[90,0,0,90,-90,0]
 for(let i=0;i<6;i++){
   m.multiply(new Matrix4().makeRotationZ(q[i]))
   m.multiply(new Matrix4().makeTranslation(a[i],0,d[i]))
   m.multiply(new Matrix4().makeRotationX(alpha[i]*rad))
   result.push(point())
 }
 m.multiply(new Matrix4().makeTranslation(0,0,145))
 result.push(point())
 result.up=new Vector3().setFromMatrixColumn(m,0)
 return result
}
const axes=Array.from({length:6},(_,i)=>'j'+i)
function order(g,k,v){
 const [lo,hi]=limits[k]
 g[k]=Math.max(lo,Math.min(hi,v))
 if(k==='orbit'||k==='tray'){
   g.retreat=300; g.jaw=25
   for(const a of axes)g[a]=0
   g[k==='orbit'?'tray':'orbit']=0
   g.probe=k==='orbit'&&v?490:0
 }else if(k==='retreat'||k==='probe'||axes.includes(k)){
   g.tray=g.orbit=0
   if(k!=='probe')g.probe=0
   if(k==='retreat') {for(const a of axes)g[a]=0;g.jaw=v>20?25:6}
   if(axes.includes(k))g.retreat=300
 }
}
export function command(s,k,v){s.auto=false;order(s.goal,k,v)}
export function cycle(s){
 Object.assign(s.goal,state().goal)
 s.auto=true;s.clock=0;s.next=0;s.homing=true
}
const program=[[0,'tension',25],[1.1,'tension',96],[2.4,'retreat',300],[3.8,'orbit',360],[4.6,'turn',-26],[6,'elbow',48],[7.6,'grasp',80],[9,'turn',19],[9.4,'grasp',18],[9.8,'elbow',20],[11,'tray',900],[14,'tray',0],[17,'retreat',0],[19.6,'tension',76]]
function move(a,b,amount){return a+Math.sign(b-a)*Math.min(Math.abs(b-a),amount)}
const speed={retreat:205,tray:410,orbit:74,probe:360,jaw:45,turn:28,elbow:35,tension:49,layer:80}
export function step(s,dt){
 s.t+=dt;s.liquidTime+=dt*s.flow*.01
 const g=s.goal
 if(s.auto&&s.homing)s.homing=Object.keys(g).some(k=>s[k]!==g[k])
 if(s.auto&&!s.homing){
   s.clock+=dt
   while(s.next<program.length&&s.clock>=program[s.next][0]){
     const [,k,v]=program[s.next++];order(g,k,v)
   }
   if(s.clock>21)s.auto=false
 }
 if(s.orbit===360&&g.orbit===0)s.orbit=0
 const changing=s.orbit!==g.orbit||s.tray!==g.tray
 const rotating=s.orbit!==g.orbit
 const adjusted=axes.some(k=>s[k]!==0)
 const clear=s.retreat===300&&!adjusted
 const target={...g}
 if(changing){
   target.retreat=300;target.jaw=25
   if(rotating)target.probe=490
   if(!clear||s.tray!==0||s.probe<490)target.orbit=s.orbit
   if(!clear||s.orbit!==0)target.tray=s.tray
   for(const a of axes)target[a]=0
 }
 if(adjusted&&target.retreat<300){target.retreat=300;target.jaw=25}
 if(s.retreat!==target.retreat&&s.jaw<21){target.jaw=25;target.retreat=s.retreat}
 if(s.retreat>0&&s.retreat!==g.retreat)target.jaw=25
 if(s.retreat!==300)for(const a of axes)target[a]=0
 for(const k in g)s[k]=move(s[k],target[k],dt*(speed[k]||(axes.includes(k)?18:120)))
 s.phase=s.auto&&s.homing?'演示准备':s.tray?'托盘移送':s.orbit?'环轨换位':adjusted?'关节微调':s.retreat===300?'退臂待机':s.retreat?'工具进退':s.jaw>12?'夹爪张开':'胸前对位'
}

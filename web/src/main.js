import {dancePlayer} from './dance-player.js'
import {shots as matchingShots} from './plates.js'
import files from 'project-assets'
import {glb} from './snapshot.js'
import {film} from './film.js'
import {T,V} from './parts.js'
import {OrbitControls} from 'three/addons/controls/OrbitControls.js'
import {materials,studio} from './optics.js'
import {lab} from './lab.js'
import {arm} from './arm.js'
import {bench} from './bench.js'
import {buildRobot} from './performance/station.js'
import {state,command,cycle,limits,step,joints,rad,toolPath} from './motion.js'
const $=q=>document.querySelector(q)
const scene=new T.Scene(),cam=new T.PerspectiveCamera(38,1,3,13500)
const renderer=new T.WebGLRenderer({antialias:true,powerPreference:'high-performance',preserveDrawingBuffer:true})
renderer.toneMapping=T.ACESFilmicToneMapping;renderer.toneMappingExposure=1.06
renderer.transmissionResolutionScale=.7
renderer.shadowMap.enabled=true;renderer.shadowMap.type=T.PCFSoftShadowMap
$('#viewport').append(renderer.domElement)
const controls=new OrbitControls(cam,renderer.domElement)
controls.enableDamping=true;controls.dampingFactor=.13;controls.minDistance=160;controls.maxDistance=5800
controls.minPolarAngle=.07;controls.maxPolarAngle=Math.PI*.86;controls.target.set(0,1400,0)
let s=state(),paused=false,tab=0,preset=0,transition,fieldRefs={},msgTimer
const M=materials(),light=studio(renderer,scene),updateLab=lab(scene,M),updateArm=arm(scene,M),table=bench(scene,M),robot=buildRobot(table.carrier,M)
const render=film(renderer,scene,cam)
const walls=scene.children.filter(o=>o.userData.wall)
const facePanel=robot.base.getObjectByName('面甲')
const leftHand=robot.base.getObjectByName('灵巧手'),leftElbow=robot.base.getObjectByName('肘关节')
let trackPoint
function spot(i){
 if(i===8)return scene.getObjectByName('辅助照明').getWorldPosition(new T.Vector3())
 if(i===4)return V(toolPath(s).at(-1)).sub(V([64,1679,159]))
 if(i===6)return leftHand.localToWorld(new T.Vector3())
 if(i===7)return leftElbow.localToWorld(new T.Vector3(0,34,0))
 return null
}
const views=[
 ['工位全景',...matchingShots[41]],
 ['机体',matchingShots[38][0],[-22,1610,-7],21.8,17,1],
 ['头部',matchingShots[39][0],[-18,2013,-9],23.5,21,2.5],
 ['背挂',matchingShots[40][0],[42,1600,-35],20,-62,3],
 ['夹爪',[-308,1780,586],[56,1678,163],25],
 ['送丝',[-1268,1530,1023],[-669,1305,55],45],
 ['手部',[-342,64,440],[0,0,0],31],
 ['肩肘',[-705,68,895],[0,0,0],38],
 ['无人机',[-207,394,663],[0,-35,0],38]
]
const tabs=[
 ['机械臂',[['orbit','环轨转角','°'],['retreat','工具退让','mm'],['jaw','夹爪开度','mm'],['tension','送丝张力','%']]],
 ['机体',[['turn','头部转向','°'],['nod','俯仰','°'],['elbow','肘部屈曲','°'],['spread','双臂外展','°'],['grasp','手指弯曲','°'],['layer','躯干分层','%'],['mask','面甲分离','%']]],
 ['工位',[['tray','托盘行程','mm'],['probe','检测相机下降','mm'],['flow','循环流速','%'],['sway','纤维摆幅','%'],['light','工作照明','%']]],
 ['镜头',[['bloom','Bloom 柔光','%'],['exposure','曝光','%'],['focus','景深强度','%'],['grade','电影调色','%']]]
]
function lensDistance(){
 const d=cam.position.distanceTo(controls.target)
 if(preset===8)return d*.97
 if(preset!==2||transition||!s.mask)return d
 const point=facePanel.localToWorld(new T.Vector3(0,0,48))
 const z=cam.getWorldDirection(new T.Vector3()).dot(point.sub(cam.position))
 return T.MathUtils.lerp(d,Math.max(120,z),Math.min(1,s.mask/36))
}
function msg(t){$('#msg').textContent=t;clearTimeout(msgTimer);msgTimer=setTimeout(()=>$('#msg').textContent='',2300)}
function btn(root,name,fn){const b=document.createElement('button');b.textContent=name;b.onclick=fn;$(root).append(b);return b}
function active(id,i){[...$(id).children].forEach((b,k)=>{b.classList.toggle('active',i===k);b.setAttribute('aria-pressed',i===k)})}
function moveView(i,instant=false){
 delete document.body.dataset.camera;preset=i;active('#views',i)
 if(i===8){s.drone=true;updateLab(s);if(tab===2)tabView(2)}
 const [,pos,target,fov,turn,nod]=s.dance&&i===0?['舞台',[1110,1740,2980],[0,1720,0],28.7]:views[i]
 if(!paused&&!s.auto&&!s.dance){
    if(!s.manualHead)Object.assign(s.goal,{turn:turn??26,nod:nod??5})
    if(!s.manualMechanism){
       if(i===3)command(s,'orbit',100)
       else if(s.goal.orbit===100)command(s,'retreat',0)
    }
 }
 trackPoint=spot(i)
 const offset=(i===1||i===2||i===3)?s.tray:0
 transition={src:cam.position.clone(),dst:V(pos).add(trackPoint||V([0,0,offset])),a:controls.target.clone(),b:V(target).add(trackPoint||V([0,0,offset])),from:cam.fov,fov,t:instant?1:0}
 if(instant)cameraTick(0)
}
function cameraTick(dt){
 if(trackPoint){
   const p=spot(preset),d=p.clone().sub(trackPoint)
   trackPoint=p;cam.position.add(d);controls.target.add(d)
   if(transition)for(const k of ['a','b','src','dst'])transition[k].add(d)
 }
 if(transition){
  const a=transition
  a.t=Math.min(1,a.t+dt*1.35)
  const t=a.t*a.t*(3-2*a.t)
  // Interpolate camera angles, so rear views go around rather than through the assembly.
  const q=new T.Spherical().setFromVector3(a.src.clone().sub(a.a)),p=new T.Spherical().setFromVector3(a.dst.clone().sub(a.b))
  if(q.radius<20||a.t===1)q.copy(p)
  q.theta+=Math.atan2(Math.sin(p.theta-q.theta),Math.cos(p.theta-q.theta))*t
  q.phi+=(p.phi-q.phi)*t;q.radius+=(p.radius-q.radius)*t
  controls.target.lerpVectors(a.a,a.b,t);cam.position.setFromSpherical(q).add(controls.target)
  cam.fov=a.from+(a.fov-a.from)*t;project()
  if(a.t===1){transition=null;document.body.dataset.camera=String(preset)}
 }
 controls.update()
}
function project(){
 const w=innerWidth,h=innerHeight,hidden=document.body.classList.contains('clean'),mobile=matchMedia('(max-width:720px),(max-aspect-ratio:4/5)').matches
 const room=hidden||mobile?0:$('aside').offsetWidth+23
 const usable=mobile&&!hidden?h*.59:h*.93
 const ratio=(w-room)/usable,min=preset===0?1.63:preset===5?.95:.74
 cam.zoom=Math.min(1,ratio/min)*usable/h
 cam.setViewOffset(w,h,room*.45,hidden||!mobile?0:.18*h,w,h)
 cam.updateProjectionMatrix()
}
function resize(){renderer.setPixelRatio(Math.min(devicePixelRatio,1.6));renderer.setSize(innerWidth,innerHeight);project()}
window.addEventListener('resize',resize)
controls.addEventListener('start',()=>{transition=null;active('#views',-1)})
function togglePause(next){
 paused=next;$('#pause').textContent=paused?'继续':'暂停'
}
function control(k,v){
 if(s.auto)msg('已切换至手动操作')
 if((k==='orbit'||k==='tray'||/^j\d/.test(k))&&s.retreat<300)msg(k==='orbit'?'先松夹、退臂并降下相机，再换位':'先松夹并退臂，再移动机构')
 if(['turn','nod'].includes(k))s.manualHead=true
 if(['retreat','orbit','jaw','probe','tray'].includes(k)||/^j\d/.test(k))s.manualMechanism=true
 togglePause(false);command(s,k,v)
}
function field(root,[key,label,unit]){
 const [min,max]=limits[key],el=document.createElement('label');el.className='field'
 el.innerHTML='<span class="row"><span>'+label+'</span><output></output></span><input type="range" aria-label="'+label+'" min="'+min+'" max="'+max+'" value="'+s.goal[key]+'">'
 const input=el.querySelector('input')
 input.oninput=()=>control(key,Number(input.value))
 fieldRefs[key]={input,out:el.querySelector('output'),unit};root.append(el)
}
function tabView(i){
 tab=i;active('#tabs',i);fieldRefs={}
 const section=$('#sliders');section.replaceChildren()
 for(const row of tabs[i][1])field(section,row)
 if(i===0){
   const a=document.createElement('details')
   a.innerHTML='<summary>六轴微调</summary><div class="note">相对退臂姿态调整，每轴 ±15°。自由试姿未做碰撞保护。</div>'
   for(let j=0;j<6;j++)field(a,['j'+j,['J1　基座','J2　肩轴','J3　肘轴','J4　腕一','J5　腕二','J6　腕三'][j],'°'])
   section.append(a)
 }else if(i===1){
   const toggle=document.createElement('label');toggle.className='switch'
   toggle.innerHTML='完整网格 · 921 万面<input type="checkbox" aria-label="完整网格">'
   const input=toggle.querySelector('input')
   input.checked=robot.full
   input.onchange=async()=>{
      input.disabled=true
      if(input.checked)msg('正在载入完整机体')
      try{
        await robot.setDetail(input.checked)
        robot.update(s);previousFrame=''
        msg(robot.full?'已切换完整网格':'已切换实时网格')
      }catch(err){console.error(err);msg('完整网格载入失败，请检查资源')}
      finally{input.checked=robot.full;input.disabled=false}
   }
   section.append(toggle)
   const d=document.createElement('div');d.className='note';d.id='stroke';section.append(d)
 }else if(i===2){
   const d=document.createElement('label');d.className='switch';d.innerHTML='无人机照明<input type="checkbox" aria-label="无人机照明">';section.append(d)
   const cb=d.querySelector('input');cb.checked=s.drone!==false;cb.onchange=()=>{s.drone=cb.checked;updateLab(s);previousFrame=""}
   const qa=d.cloneNode(true);qa.firstChild.textContent='电影光影';section.append(qa)
   const flag=qa.querySelector('input');flag.setAttribute('aria-label','电影光影');flag.checked=s.quality!==false;flag.onchange=()=>s.quality=flag.checked
 }else{
   const hint=document.createElement("div");hint.className="note";hint.textContent="开启工位的电影光影后，可调柔光、景深和冷暖色调。";section.append(hint)
 }
 sync()
}
// Pick a rigid link or its flexible attachments, preserving the camera on single click.
const pickRay=new T.Raycaster()
let down=null
function selected(e){
 pickRay.setFromCamera(new T.Vector2(e.clientX/innerWidth*2-1,1-e.clientY/innerHeight*2),cam)
 const roots=scene.children.filter(o=>o.visible&&o.isGroup&&o.name)
 for(const hit of pickRay.intersectObjects(roots,true)){
   let p=hit.object,hidden=false,name=''
   while(p&&p!==scene){if(!p.visible)hidden=true;name=name||p.name;p=p.parent}
   if(hidden||hit.object.isSprite)continue
   if(/^J[1-7]$|夹指|滑座|环轨/.test(name))return [0,4,name==='J7'?'夹爪':name]
   if(/指|掌壳|灵巧手/.test(name))return [1,6,'灵巧手']
   if(/肩轴|肘关节|前臂/.test(name))return [1,7,'肩肘']
   if(/颈轴|面甲|枕架/.test(name))return [1,2,'颈轴']
   if(/白翎|肩轴|肘关节|前臂|灵巧手/.test(name))return [1,1,name]
   if(/辅助照明/.test(name))return [2,8,name]
   if(/检测相机|影像监视器/.test(name))return [2,0,name]
   if(/背挂|背部悬臂/.test(name))return [2,3,'背挂托盘']
   if(/白色滑台|伸缩导轨/.test(name))return hit.point.x<-450&&hit.point.y>1050?[0,5,'纤维送丝']:[2,0,'工作台']
 }
}
const canvas=renderer.domElement
canvas.addEventListener('pointerdown',e=>{down=e.button===0&&e.isPrimary?[e.clientX,e.clientY]:null})
canvas.addEventListener('pointerup',e=>{
 if(s.dance)return
 if(!down||Math.hypot(e.clientX-down[0],e.clientY-down[1])>5)return
 down=null
 const hit=selected(e)
 if(!hit)return
 const [i,,label]=hit
 if(document.body.classList.contains('clean'))hide()
 tabView(i);msg(label+'　·　'+tabs[i][0]+'控制')
 const d=$('details')
 if(d&&/^J[1-6]$/.test(label)){
    d.open=true
    const el=d.querySelectorAll('input')[Number(label[1])-1]
    el.focus({preventScroll:true});el.scrollIntoView({block:'nearest'})
 }else $('aside').scrollTop=0
})
canvas.addEventListener('dblclick',e=>{const hit=selected(e);if(hit)moveView(hit[1])})
function sync(){
 if(s.dance){dancer.sync();return}
 for(const [key,ref] of Object.entries(fieldRefs)){
  const display=Math.round(s[key])
  if(!ref.input.matches(":active"))ref.input.value=s.auto?display:s.goal[key]
  ref.input.style.setProperty('--at',((ref.input.value-ref.input.min)/(ref.input.max-ref.input.min)*100)+'%')
  const txt=display+' <em>'+ref.unit+'</em>'
  if(ref.last!==display)ref.out.innerHTML=txt
  ref.last=display
 }
 if(tab===1)$('#stroke').textContent='BL-01 V4　/　48 根骨骼　/　躯干 100% 隐藏外束'
 $('#mode').textContent=paused?'已暂停':s.auto?'演示中':'手动'
 $('#phase').textContent=s.phase
 $('#run').innerHTML=s.auto?'<span>■</span> 结束演示':'<span>▶</span> 装配演示'
 $('.progress div').style.width=s.auto?s.clock/21*100+'%':'0'
}
function reset(){dancer.exit();s=state();togglePause(false);tabView(0);moveView(0)}
function run(){
 togglePause(false)
 if(s.auto){s.auto=false;s.clock=0;sync()}
 else{cycle(s);moveView(0);tabView(0)}
}
const gallery=$('#part'),image=$('#partImage')
function showRef(i){
 active('#partTabs',i);image.src=files['ref'+i];image.classList.remove('zoom')
 if(!gallery.open)gallery.showModal()
}
;['面甲与枕架','灵巧手','肩肘与肌束','工位多视角','工位拆件'].forEach((name,i)=>btn('#partTabs',name,()=>showRef(i)))
$('#parts').onclick=()=>showRef(preset===6?1:preset===2?0:preset===0||preset===3?3:preset===5?4:2)
$('#closePart').onclick=()=>gallery.close()
image.onclick=()=>image.classList.toggle('zoom')
function hide(){document.body.classList.toggle('clean');project()}
async function full(){
 try{if(document.fullscreenElement)await document.exitFullscreen();else await document.documentElement.requestFullscreen()}
 catch{msg('当前窗口不支持全屏，请在浏览器打开')}
}
$('#home').onclick=reset;$('#panels').onclick=hide;$('#run').onclick=run;$('#fullscreen').onclick=full
$('#pause').onclick=()=>{togglePause(!paused);sync()}
$('#glb').onclick=async()=>{
 const button=$('#glb');button.disabled=true
 msg('正在打包三维模型…')
 try{
   const blob=await glb(scene)
   const a=document.createElement('a'),url=URL.createObjectURL(blob)
   a.href=url;a.download='B4-01_BL-01_V4.glb';a.click()
   setTimeout(()=>URL.revokeObjectURL(url),30000)
   msg('已导出工位和当前姿态 · '+Math.round(blob.size/1048576)+' MB')
 }catch(e){console.error(e);msg('导出失败，请检查浏览器剩余内存')}
 finally{button.disabled=false}
}
$('#shot').onclick=()=>{
 render(lensDistance(),s)
 const a=document.createElement('a');a.download='BL-01_'+views[preset][0]+'.png';a.href=renderer.domElement.toDataURL();a.click();msg('已保存画面')
}
tabs.forEach(([name],i)=>btn('#tabs',name,()=>tabView(i)))
views.forEach(([name],i)=>btn('#views',name,()=>moveView(i)))
window.addEventListener('keydown',e=>{
 if(gallery.open)return
 if(e.altKey||e.ctrlKey||e.metaKey||e.repeat)return
 if(e.code==='Space'){e.preventDefault();togglePause(!paused);sync()}
 if(e.code==='KeyH')hide()
 if(e.code==='KeyF')full()
 if(e.code==='KeyS')$('#shot').click()
 if(e.code==='KeyR')reset()
 if(/^[1-9]$/.test(e.key))moveView(Number(e.key)-1)
})
const dancer=dancePlayer({state:()=>s,paused:()=>paused,pause:value=>{
    togglePause(value);if(s.dance){robot.update(s);dancer.sync();previousFrame=''}
},moveView,tabView})
resize();tabView(0);moveView(0,true)
let last=performance.now(),ui=0,frames=0,previousFrame=''
function frameKey(){return [...cam.matrixWorld.elements,...cam.projectionMatrix.elements,s.quality].join(',')}
function tick(t){
 const dt=Math.min(.1,Math.max(.001,(t-last)/1000));last=t
 if(!paused){
  const shift=s.tray;step(s,dt)
  if(s.dance)dancer.tick(dt)
  if(preset>=1&&preset<=3&&s.tray!==shift){
    const dz=s.tray-shift
    cam.position.z+=dz;controls.target.z+=dz
    if(transition)for(const p of ['a','b','src','dst'])transition[p].z+=dz
  }
  M.flow.value+=dt*s.flow*.043;M.strength.value=.19+s.flow*.008
  light(s.light/100);updateLab(s);const tip=updateArm(s);table.update(s,tip);robot.update(s)
 }
 cameraTick(dt)
 if(t-ui>100){sync();ui=t}
 for(const o of walls)o.visible=o.userData.wall(cam.position)
 const key=paused?frameKey():''
 if(!paused||key!==previousFrame)render(lensDistance(),s)
 previousFrame=key
 if(++frames===2)$('#loading').hidden=true
 requestAnimationFrame(tick)
}
robot.ready.then(()=>requestAnimationFrame(tick))

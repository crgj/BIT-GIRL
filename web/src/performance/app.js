import {materialPreview} from './preview.js'
import {Studio} from './studio.js'
import {icon} from './icons.js'
import data from '../../assets/v4/scene.json' with {type:'json'}
const $=s=>document.querySelector(s)
const all=s=>[...document.querySelectorAll(s)]
const viewport=$('#viewport'),video=$('#movie'),range=$('#range'),play=$('#play')
const total=data.frames, fps=data.fps
const body=document.body
const two=x=>String(x).padStart(2,'0')
const press=(el,ok)=>el.setAttribute('aria-pressed',String(ok))
let stage,playing=false,loop=true,speed=1,frame=0,mode='follow',complete,quality='auto',request=0,ready=false,timer
const revealSeconds=2.64
let ignition=null,preview
let last=0,shown=-1,flowRate=1
function message(text){
 clearTimeout(timer);$('#toast').hidden=false;$('#toast').textContent=text
 timer=setTimeout(()=>$('#toast').hidden=true,2400)
}
function transport(){
 range.value=Math.floor(frame)
 range.style.setProperty('--p',Math.min(100,100*frame/(total-1))+'%')
 const second=Math.floor(frame/fps)
 $('#time').textContent='00:'+two(second)
 const cue=data.cuts.findLastIndex(c=>c.frame<=frame+1)
 if(cue!==shown){shots.forEach((b,i)=>press(b,i===cue));shown=cue}
 range.setAttribute('aria-valuetext','第 '+(Math.floor(frame)+1)+' 帧 · '+data.cuts[cue].name)
}
function sync(){
 if(mode==='compare' && Number.isFinite(video.duration))video.currentTime=Math.min(frame/fps,video.duration-.001)
}
function seek(f){
 frame=Math.min(total-1,Math.max(0,f));sync();transport()
 if(ready){stage.fibreTime=frame/fps;stage.liquidTime=frame/fps*flowRate}
 last=performance.now()
 if(ready)stage.dirty=true
}
function useLevel(key){
 stage.setLevel(key)
 body.dataset.active=stage.state
 const faces=stage.levels[stage.state].children.reduce((n,m)=>n+(m.visible?m.geometry.index.count/3:0),0)
 $('#faces').textContent=(faces/10000).toFixed(1)+' 万三角面'
 $('#live').textContent=stage.state==='detail'?'完整网格':'实时渲染'
}
async function refresh(){
 const ticket=++request
 const desired=quality==='auto'?(playing?'motion':'detail'):quality
 if(desired==='detail'&&!stage.levels.detail){
   $('#live').textContent='正在载入完整网格'
   try{
     complete??=stage.level('detail').then(buffers=>stage.attach('detail',buffers))
     await complete
   }catch(e){
     complete=null;message('完整网格载入失败，已保留实时网格');console.error(e)
     $('#quality').value=quality='motion';useLevel('motion');return
   }
 }
 if(ticket===request)useLevel(desired)
}
function toggle(on){
 if(!ready)return
 if(on&&frame>=total-1)seek(0)
 playing=on
 last=performance.now()
 if(!playing){
   video.pause()
   frame=Math.floor(frame);transport();sync();stage.dirty=true
 }
 else if(mode==='compare'){sync();video.play().catch(()=>{if(playing&&mode==='compare')toggle(false)})}
 play.setAttribute('aria-label',on?'暂停':'播放');icon(play,on?'pause':'play')
 refresh()
}
function setMode(value){
 if(!ready)return
 if(value==='compare')clean(false)
 mode=value;body.dataset.mode=value
 stage.image.matchPlate.value=mode==='compare'
 for(const b of all('nav button'))press(b,b.id===mode)
 $('#views').hidden=mode!=='free'
 video.hidden=mode!=='compare'
 if(mode==='compare'){
   $('#panel').hidden=true
   video.playbackRate=speed;sync()
   if(playing)video.play().catch(()=>toggle(false))
 }else video.pause()
 stage.view(mode==='free'?'orbit':'follow')
 stage.resize()
 if(mode!=='free')all('#views button').forEach(b=>press(b,false))
}
for(const b of all('[data-icon]'))icon(b)
const shots=data.cuts.map(({frame:f,name},i)=>{
 const b=document.createElement('button')
 b.innerHTML='<img alt="" src="assets/v4/cue'+i+'.webp"><span><small>'+two(i+1)+'</small>'+name+'</span>'
 b.title=name+' · 第 '+f+' 帧'
 b.onclick=()=>{if(mode==='free')setMode('follow');seek(f-1)}
 $('#shots').append(b)
 if(i){const tick=document.createElement('i');tick.style.left=((f-1)*100/(total-1))+'%';$('#ticks').append(tick)}
 return b
})
for(const b of all('nav button'))b.onclick=()=>setMode(b.id)
$('#prev').onclick=()=>shots[(shown+shots.length-1)%shots.length].click()
$('#next').onclick=()=>shots[(shown+1)%shots.length].click()
play.onclick=()=>toggle(!playing)
$('#loop').onclick=e=>{loop=!loop;press(e.currentTarget,loop)}
$('#speed').onclick=e=>{
 const rates=[.25,.5,1,1.5,2];speed=rates[(rates.indexOf(speed)+1)%rates.length]
 e.currentTarget.textContent=speed+'×';video.playbackRate=speed
}
$('#quality').onchange=e=>{quality=e.target.value;if(ready)refresh()}
range.oninput=()=>seek(+range.value)
video.onloadedmetadata=sync
video.onended=()=>{if(mode==='compare'&&playing){if(loop){seek(0);video.play().catch(()=>toggle(false))}else toggle(false)}}
function tick(now){
 if(playing){
    const before=Math.floor(frame)
    frame=mode==='compare'?video.currentTime*fps:frame+Math.max(now-last,0)*fps*speed/1000
    const elapsed=Math.max(0,now-last)*.001*speed
    stage.fibreTime=(stage.fibreTime??before/fps)+elapsed
    stage.liquidTime=(stage.liquidTime??before/fps)+elapsed*flowRate
    last=now
    if(frame>=total){
       if(loop)frame=frame%total
       else{frame=total-1;toggle(false)}
    }
    if(before!==Math.floor(frame)){stage.dirty=true;transport()}
 }
 if(ignition!==null){
    const phase=Math.max(0,Math.min(1,(now-ignition.started)/(revealSeconds*1000)))
    stage.u.reveal.value=phase
    if(!playing)stage.liquidTime=(stage.liquidTime??frame/fps*flowRate)+Math.max(0,phase-ignition.previous)*revealSeconds*flowRate
    ignition.previous=phase
    stage.dirty=true
    if(phase===1)ignition=null
 }
 preview.update(now)
 if(stage.dirty)stage.render(Math.min(total-1,Math.floor(frame)),false)
 requestAnimationFrame(tick)
}
function inspect(key){
 if(mode!=='free')setMode('free')
 if(key==='palm'){toggle(false);seek(287)}
 stage.view(key)
 for(const b of all('[data-view]'))press(b,b.dataset.view===key)
}
for(const b of all('[data-view]'))b.onclick=()=>inspect(b.dataset.view)
$('#home').onclick=()=>inspect('front')
function zoom(step){
 if(mode!=='free')setMode('free')
 const {orbit,cam}=stage
 const distance=Math.max(.1,Math.min(6,cam.position.distanceTo(orbit.target)*step))
 cam.position.sub(orbit.target).setLength(distance).add(orbit.target)
 orbit.update();stage.dirty=true
}
$('#zoomIn').onclick=()=>zoom(.8)
$('#zoomOut').onclick=()=>zoom(1.25)
function detach(){
 if(!ready||mode==='compare')return
 if(mode!=='free')setMode('free')
 for(const b of all('[data-view]'))press(b,false)
}
let pressPoint
viewport.addEventListener('pointerdown',e=>{
 pressPoint={x:e.clientX,y:e.clientY,mode}
 detach()
},true)
viewport.addEventListener('wheel',detach,{capture:true,passive:true})
viewport.addEventListener('dblclick',()=>setMode('follow'))
$('#edit').onclick=()=>{$('#panel').hidden=false}
$('#close').onclick=()=>$('#panel').hidden=true
$('#full').onclick=async()=>{
 try{if(document.fullscreenElement)await document.exitFullscreen();else await body.requestFullscreen()}catch{message('当前浏览器不支持全屏')}
}
$('#capture').onclick=()=>{
 if(!ready)return
 stage.render(Math.floor(frame),false)
 stage.gl.domElement.toBlob(blob=>{
   if(!blob)return message('无法保存画面')
   const a=document.createElement('a');a.href=URL.createObjectURL(blob);a.download='BL01_'+String(Math.floor(frame)+1).padStart(3,'0')+'.png';a.click()
   setTimeout(()=>URL.revokeObjectURL(a.href),5000)
 })
}
function panels(){
 const modes=all('#finish button')
 const coat=$('#coat')
 modes.forEach((b,i)=>b.onclick=()=>{
    const white=stage.white
    const animate=i===0&&white&&!matchMedia('(prefers-reduced-motion: reduce)').matches
    ignition=animate?{started:performance.now(),previous:0}:null
    preview.clear()
    stage.finish(i)
    body.classList.toggle('white',i===1)
    if(animate)stage.u.reveal.value=0
    modes.forEach(k=>press(k,k===b))
    coat.title=i===1?'显现材质':'切到白模'
    coat.setAttribute('aria-label',coat.title)
    coat.toggleAttribute('data-white',i===1)
 })
 coat.onclick=()=>modes[stage.white?0:1].click()
 for(const [key,label] of Object.entries({head:'头部',body:'躯干与肩壳',hands:'双手',fibres:'肌束与接头',circuit:'循环管路',liner:'透光内衬'})){
   const el=document.createElement('label')
   el.innerHTML='<input type="checkbox" checked data-part="'+key+'">'+label
   $('#layers').append(el)
   el.firstChild.onchange=e=>{stage.hidden[e.target.checked?'delete':'add'](key);useLevel(stage.state)}
 }
 function slider(parent,key,label,min,max,value,cb){
   const line=document.createElement('label')
   line.className='control';line.innerHTML='<span>'+label+'</span><input type="range" aria-label="'+label+'" min="'+min+'" max="'+max+'" value="'+value+'"><output></output>'
   const input=line.querySelector('input')
   if(parent==='#pose')input.dataset.bone=key
   input.oninput=()=>{const x=+input.value;cb(x);line.lastChild.value=x+(parent==='#pose'?'°':'%');stage.dirty=true}
   line.lastChild.value=value+(parent==='#pose'?'°':'%')
   $(parent).append(line)
 }
 slider('#effects','flow','循环流速',0,150,100,x=>flowRate=x*.01)
 slider('#effects','sway','纤维摆幅',0,200,100,x=>stage.strength=x*.01)
 slider('#grade','gain','曝光',65,135,100,x=>stage.image.gain.value=x*.01)
 slider('#grade','glow','柔光',0,150,24,x=>stage.image.glow.value=x*.01)
 for(const [bone,name,lim] of [['head','转头',30],['thorax','转身',13],['upper_arm.R','右肩',17],['forearm.R','右肘',24],['upper_arm.L','左肩',17],['forearm.L','左肘',24],['digits','屈指',12]])
   slider('#pose',bone,name,-lim,lim,0,x=>{
     if(bone==='digits'){
       for(const b of data.bones)if(/^(little|index|ring|middle|thumb)\./.test(b.name))stage.rig.offset(b.name,b.name.startsWith('thumb')?x*.45:x)
     }else stage.rig.offset(bone,x)
   })
 $('#reset').onclick=()=>{
   for(const x of all('#panel input[type=range]')){x.value=x.defaultValue;x.oninput()}
   stage.rig.edits.clear();stage.hidden.clear();useLevel(stage.state)
   for(const c of all('#panel input[type=checkbox]'))c.checked=true
   modes[0].click()
 }
}
function clean(on){
 if(!ready||(mode==='compare'&&on))return
 body.classList.toggle('clean',on)
 press($('#clean'),on)
 $('#panel').hidden=true
 stage.resize()
}
$('#clean').onclick=()=>clean(true)
viewport.addEventListener('click',e=>{
 if(!pressPoint||!body.classList.contains('clean')||Math.hypot(e.clientX-pressPoint.x,e.clientY-pressPoint.y)>=5)return
 if(mode!==pressPoint.mode)setMode(pressPoint.mode)
 clean(false)
})
window.addEventListener('keydown',e=>{
 if(!ready||e.ctrlKey||e.metaKey||e.altKey)return
 if(e.key==='Escape')clean(false)
 if(e.code==='KeyH')clean(!body.classList.contains('clean'))
 if(e.code==='Space'){e.preventDefault();toggle(!playing);return}
 if(e.target.matches('input,select'))return
 if(e.code==='ArrowRight'||e.code==='ArrowLeft'){e.preventDefault();toggle(false);seek(frame+(e.code==='ArrowRight'?1:-1))}
 if(e.code==='KeyR')inspect('front')
 if(e.code==='KeyF')$('#full').click()
 if(/^[1-5]$/.test(e.key))shots[+e.key-1].click()
})
document.addEventListener('visibilitychange',()=>{if(document.hidden&&playing)toggle(false)})
async function start(){
 try{
   transport()
   stage=new Studio(viewport,data)
   await stage.open()
   preview=materialPreview(stage)
   ready=true;panels();useLevel('motion');setMode('follow')
   stage.render(frame,false)
   $('#loading').hidden=true
   requestAnimationFrame(tick)
   setTimeout(refresh,180)
 }catch(e){
   console.error(e)
   $('#step').textContent='载入失败，请检查 WebGL 2 与 assets/v4 文件。'+e.message
   $('#loading progress').remove()
   const a=document.createElement('a');a.href='assets/v4/BL01.mp4';a.textContent='播放 Blender 原片 ↗'
   $('#loading').append(a)
 }
}
start()

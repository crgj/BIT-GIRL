import {repertoire,styles} from './dance.js'
import {command,limits} from './motion.js'
const $=q=>document.querySelector(q)
const two=n=>String(n).padStart(2,'0')
const pauseIcon='<svg viewBox="0 0 24 24"><path d="M8 5v14m8-14v14" stroke-width="4"/></svg>'
const playIcon='<svg viewBox="0 0 24 24"><path d="M6 4v16l14-8Z" fill="currentColor"/></svg>'
export function dancePlayer({state,pause,paused,moveView,tabView}){
 let id=0,genre=0,rate=1,auto=true
 const scrub=$('#scrub'),panel=$('#library')
 const current=()=>repertoire[id]
 function library(i){
   genre=i
   for(const [j,b] of [...$('#genres').children].entries())b.classList.toggle('active',i===j)
   $('#tracks').replaceChildren()
   for(const item of repertoire.filter(x=>x.style===genre)){
     const b=document.createElement('button')
     b.dataset.track=item.index
     b.innerHTML='<i>'+two(item.index+1)+'</i><span>'+item.name+'</span><small>'+item.bpm+' BPM</small><svg viewBox="0 0 24 24"><path d="M7 5v14l11-7z"/></svg>'
     b.onclick=()=>select(item.index);b.classList.toggle('active',item.index===id)
     $('#tracks').append(b)
   }
 }
 styles.forEach((style,i)=>{
   const b=document.createElement('button')
   b.textContent=style;b.onclick=()=>library(i);$('#genres').append(b)
 })
 function select(next){
   const s=state(),old=s.dance
   id=(next+repertoire.length)%repertoire.length
   s.dance={track:current(),time:0,mix:0,ready:old?.ready??false}
   $('#meter').textContent=two(id+1)+' / 36'
   $('#subject').textContent=styles[current().style]+'　/　'+current().name
   $('#playing').textContent=current().name
   library(current().style)
   pause(false)
 }
 function show(value){
   const s=state()
   $('#assemblyPanel').hidden=value;panel.hidden=!value
   document.body.classList.toggle('dancing',value)
   $('#assembly').classList.toggle('selected',!value)
   $('#dance').classList.toggle('selected',value)
   $('#location').textContent=value?'MOTION　/　36':'B4 — 01'
   $('#console').scrollTop=0
   if(value){
      s.manualMechanism=true;s.manualHead=true
      command(s,'orbit',125)
      Object.assign(s.goal,{mask:0,layer:0,turn:0,nod:0,elbow:12,spread:0,grasp:8})
      select(id);moveView(0)
   }else{
      s.dance=null;delete document.body.dataset.phrase;s.manualMechanism=false;s.manualHead=false
      $('#subject').textContent='仿生机体　·　核心组装工位'
   }
 }
 function exit(){
   if(!state().dance)return
   show(false);pause(false)
   command(state(),'retreat',0);tabView(0);moveView(0)
 }
 $('#assembly').onclick=exit
 $('#dance').onclick=()=>{if(!state().dance)show(true)}
 $('#prevDance').onclick=()=>select(id-1)
 $('#nextDance').onclick=()=>select(id+1)
 $('#playDance').onclick=()=>pause(!paused())
 $('#repeat').onclick=e=>{
   auto=!auto
   e.currentTarget.setAttribute('aria-pressed',auto)
   e.currentTarget.title=auto?'顺序连播':'单段循环'
   e.currentTarget.setAttribute('aria-label',e.currentTarget.title)
 }
 $('#rate').onclick=e=>{
   const options=[.5,.75,1,1.25,1.5]
   rate=options[(options.indexOf(rate)+1)%options.length]
   e.currentTarget.textContent=rate+'×'
 }
 scrub.oninput=()=>{
    const d=state().dance
    if(!d?.ready)return
    d.time=+scrub.value*current().seconds*.001;d.mix=1
    pause(true)
 }
 function tick(dt){
   const s=state(),d=s.dance
   if(!d)return
   d.ready=s.orbit===125&&s.retreat===limits.retreat[1]&&s.tray===0&&s.probe===490&&s.layer===0&&s.mask===0
   if(!d.ready)return
   d.mix=Math.min(1,d.mix+dt*1.55)
   d.time+=dt*rate
   if(d.time>=d.track.seconds){
      d.time%=d.track.seconds
      if(auto)select(id+1)
   }
 }
 function sync(){
    const d=state().dance
    if(!d)return
    $('#mode').textContent=paused()?'已暂停':d.ready?'舞蹈中':'准备中'
    $('#beat').textContent=d.ready?two(Math.min(16,Math.floor(d.time/d.track.seconds*16)+1))+' / 16 拍':'机械臂退让中'
    scrub.disabled=!d.ready
    scrub.value=d.time*1000/d.track.seconds
    scrub.style.setProperty('--at',scrub.value/10+'%')
    const b=$('#playDance')
    b.setAttribute('aria-label',paused()?'播放':'暂停')
    b.innerHTML=paused()?playIcon:pauseIcon
    document.body.dataset.phrase=d.ready?String(id):'parking'
 }
 return {tick,sync,exit}
}

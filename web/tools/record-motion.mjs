// Deterministic screen recording of the shipping motion.html. Run from web/.
import {chromium} from 'playwright-core'
import fs from 'node:fs'
import path from 'node:path'
import {pathToFileURL} from 'node:url'
import {spawnSync} from 'node:child_process'
import assert from 'node:assert/strict'
const pilot=process.argv.includes('--pilot')
const folder=path.resolve('../BL01_Rig/cache/portrait'+(pilot?'-pilot':''))
fs.mkdirSync(folder,{recursive:true})
const browser=await chromium.launch({channel:'msedge',headless:true,args:['--disable-background-timer-throttling','--disable-renderer-backgrounding']})
const fps=24, count=30*fps
const p=await browser.newPage({viewport:{width:540,height:960},deviceScaleFactor:2,offline:true})
const cdp=await p.context().newCDPSession(p)
const errors=[]
p.on('pageerror',e=>errors.push(e.message))
try {
 // Step only the browser clock. Input, orbit controls, rig, rendering and playback use the actual app.
 await p.addInitScript(()=>{
   const callbacks=new Map()
   let id=1,now=0
   window.requestAnimationFrame=cb=>{callbacks.set(id,cb);return id++}
   window.cancelAnimationFrame=i=>callbacks.delete(i)
   Object.defineProperty(performance,'now',{value:()=>now})
   window.advance=ms=>{
     now=ms
     const live=[...callbacks.values()]
     callbacks.clear()
     for(const run of live)run(ms)
   }
 })
 await p.goto(pathToFileURL(path.resolve('motion.html')).href)
 await p.waitForFunction(()=>document.body.dataset.active==='detail',{},{polling:80,timeout:90000})
 const click=s=>p.evaluate(x=>document.querySelector(x).click(),s)
 const box=s=>p.evaluate(x=>{const {x:a,y,width:w,height:h}=document.querySelector(x).getBoundingClientRect();return [a+w/2,y+h/2,w,h]},s)
 await click('#edit')
 await click('#finish button:nth-child(2)')
 await p.evaluate(()=>{
    const cursor=document.createElement('div')
    cursor.id='gesture';cursor.style.cssText='position:fixed;z-index:100;pointer-events:none;transform:translate(-50%,-50%);width:18px;height:18px;border:1.5px solid white;border-radius:100%;box-shadow:0 1px 6px #152b4477;background:#258eeccc;display:grid;place-items:center'
    cursor.innerHTML='<i style="position:absolute;inset:-1px;border:1.5px solid #ccecff;border-radius:100%"></i><b style="width:5px;height:5px;background:white;border-radius:100%"></b>'
    document.body.append(cursor)
    advance(0)
 })
 const ease=x=>{x=Math.max(0,Math.min(1,x));return x*x*(3-2*x)}
 let target=await box('#finish button:nth-child(2)'),lastTap=0
 let origin=target,from=0,end=0,touch=1,swipe=0
 let scrollTarget=0
 const move=async (what,i,n=10)=>{
    origin=target;target=Array.isArray(what)?what:await box(what);from=i;end=i+n
 }
 const tap=async(s,i)=>{await click(s);lastTap=i}
 const turns=[
    [507,'head',27],[544,'upper_arm.R',16],[582,'forearm.R',-23],[617,'thorax',-11],[650,'digits',12]
 ]
 let slider
 const captures=[0,32,67,105,155,186,226,266,310,340,366,389,412,441,460,477,493,502,527,562,599,632,667,690,719]
 for(let i=0;i<count;i++){
   const step=(i+1)*1000/fps+(i>=39 ? .02 : 0)
   if(i===12)await move('#close',i,11)
   if(i===24)await tap('#close',i)
   if(i===25)await move('#play',i,12)
   if(i===39)await tap('#play',i)
   if(i===56)touch=0
   if(i===309){touch=1;await move('#free',i,16)}
   if(i===326){await click('#play');await tap('#free',i)}
   if(i===327)await move('[data-view=front]',i,10)
   if(i===338)await tap('[data-view=front]',i)
   if(i===339)await move([465,456],i,9)
   // Two continuous finger drags total one orbit. The screen is narrower than its height.
   for(const [a,b] of [[349,394],[400,445]]){
     if(i===a){
       const [x,y]=target
       await p.mouse.move(x,y);await p.mouse.down()
       swipe=1;lastTap=i
     }
     if(i>=a&&i<=b){
       const q=ease((i-a)/(b-a))
       target=[465-361.5*q,456+Math.sin(q*Math.PI)*(a===349?-32:32)]
       origin=target
       await p.mouse.move(...target)
     }
     if(i===b){await p.mouse.up();swipe=0}
     if(i===395)await move([465,456],i,4)
   }
   if(i===446)await move('[data-view=face]',i,8)
   if(i===455)await tap('[data-view=face]',i)
   if(i===456)await move([276,419],i,6)
   if(i>=463&&i<=477){
     await p.evaluate(d=>document.querySelector('canvas').dispatchEvent(new WheelEvent('wheel',{deltaY:d,clientX:270,clientY:410,bubbles:true,cancelable:true})), -34*Math.sin((i-462)*Math.PI/16))
     swipe=1
   }
   if(i===478){swipe=0;await move('#edit',i,8)}
   if(i===487)await tap('#edit',i)
   if(i===488){
      await move([412,640],i,5)
      scrollTarget=await p.evaluate(()=>{const b=document.querySelector('.panelbody');return b.scrollHeight-b.clientHeight})
   }
   if(i>=490&&i<=502)await p.evaluate(y=>document.querySelector('.panelbody').scrollTop=y,scrollTarget*ease((i-490)/12))
   if(i===535)await p.keyboard.press('r')
   for(const [start,bone,angle] of turns){
     if(i===start-5){
       const s='[data-bone="'+bone+'"]'
       const [x,y,w]=await box(s)
       const limit=await p.evaluate(s=>Number(document.querySelector(s).max),s)
       slider={x,y,w,s,limit}
       await move([x,y],i,5)
     }
     if(i>=start&&i<=start+19){
       const {x,y,w,s,limit}=slider
       const value=Math.round(ease((i-start)/19)*angle)
       target=[x+(w-16)*value/(limit*2),y];origin=target
       swipe=1
       if(i===start)lastTap=i
       await p.evaluate(([s,v])=>{const a=document.querySelector(s);a.value=v;a.dispatchEvent(new Event('input',{bubbles:true}))},[s,value])
       if(i===start+19)swipe=0
     }
   }
   if(i===672)await move('#close',i,7)
   if(i===680)await tap('#close',i)
   if(i===681)await move([414,440],i,6)
   if(i===688){await p.mouse.move(...target);await p.mouse.down();swipe=1;lastTap=i}
   if(i>=688&&i<=711){
     target=[414-73*ease((i-688)/23),440-10*ease((i-688)/23)];origin=target
     await p.mouse.move(...target)
   }
   if(i===711){await p.mouse.up();swipe=0;touch=0}
   const t=end>from?ease((i-from)/(end-from)):1
   const x=origin[0]+t*(target[0]-origin[0]),y=origin[1]+t*(target[1]-origin[1])
   await p.evaluate(([ms,x,y,touch,dt,down])=>{
      advance(ms)
      const g=document.querySelector('#gesture'),halo=g.firstElementChild
      Object.assign(g.style,{left:x+'px',top:y+'px',opacity:touch,scale:down?'1.08':'1'})
      halo.style.transform='scale('+(1+Math.min(1,dt/12)*2)+')'
      halo.style.opacity=Math.max(0,1-dt/12)
   },[step,x,y,touch,i-lastTap,swipe])
   if(i>=39&&i<=325)assert.equal(+await p.evaluate(()=>document.querySelector('#range').value),i-38)
   if(i%48===0||captures.includes(i)){
      console.log(i,await p.evaluate(()=>[document.querySelector('#range').value,document.body.dataset.active,document.querySelector('#finish button[aria-pressed=true]').textContent]))
      assert.equal(errors.length,0,errors.join(';'))
   }
   if(pilot&&!captures.includes(i))continue
   const shot=await cdp.send('Page.captureScreenshot',{format:'jpeg',quality:97,clip:{x:0,y:0,width:540,height:960,scale:2},fromSurface:true,optimizeForSpeed:true})
   fs.writeFileSync(path.join(folder,String(i).padStart(4,'0')+'.jpg'),Buffer.from(shot.data,'base64'))
 }
 assert.equal(await p.evaluate(()=>document.querySelector('#finish button[aria-pressed=true]').textContent),'白模')
 assert.deepEqual(await p.evaluate(()=>[...document.querySelectorAll('[data-bone]')].map(x=>+x.value)),[27,-11,16,-23,0,0,12])
}finally{await browser.close()}
if(!pilot){
 const encode=spawnSync('ffmpeg',['-v','error','-y','-framerate','24','-i',path.join(folder,'%04d.jpg'),'-frames:v','720','-vf','scale=in_range=full:out_range=limited:out_color_matrix=bt709,format=yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-c:v','libx264','-preset','slow','-crf','15','-threads','10','-movflags','+faststart','-an','BL01_白模交互展示_9x16.mp4'],{stdio:'inherit'})
 assert.equal(encode.status,0)
}

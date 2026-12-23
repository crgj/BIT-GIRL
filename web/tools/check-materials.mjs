import {chromium} from 'playwright-core'
import {pathToFileURL} from 'node:url'
import {resolve} from 'node:path'
import assert from 'node:assert/strict'
import fs from 'node:fs'
const browser=await chromium.launch({headless:true,channel:'msedge'})
const out='../BL01_Rig/cache/production'
fs.mkdirSync(out,{recursive:true})
try{
 const p=await browser.newPage({viewport:{width:540,height:960},offline:true})
 const errors=[]
 p.on('pageerror',e=>errors.push(e.message))
 p.on('console',m=>{if(m.type()==='error')errors.push(m.text().slice(-650))})
 const open=async name=>{
   await p.goto(pathToFileURL(resolve(name+'.html')).href)
   await p.locator('#loading').waitFor({state:'hidden'})
   assert.match(await p.title(),/虚拟生命研究中心/)
   const text=await p.locator('body').innerText()
   const brand=await p.locator('.brand').innerText()
   assert.match(brand,/帝京理工大学\s+虚拟生命研究中心/)
   const hierarchy=await p.locator('.brand small').first().evaluate(title=>{
     const head=title.parentElement
     return [title.getBoundingClientRect().top>head.getBoundingClientRect().top,parseFloat(getComputedStyle(title).fontSize)<parseFloat(getComputedStyle(head).fontSize)]
   })
   assert.deepEqual(hierarchy,[true,true])
   assert.doesNotMatch(text,/白翎|白领/)
 }
 await open('motion')
 for(const [width,height] of [[1440,900],[390,844],[540,960]]){
   await p.setViewportSize({width,height})
   const h=(await p.locator('#viewport').boundingBox()).height
   console.log(width,height,h)
   assert(h>=height*.8)
   assert.equal(await p.evaluate(()=>document.documentElement.scrollWidth),width)
   await p.screenshot({path:out+'/player'+width+'.png'})
 }
 await p.waitForFunction(()=>document.body.dataset.active==='detail')
 await p.click('#edit');await p.click('#finish button:nth-child(2)');await p.click('#close')
 const samples=[]
 const sample=async name=>{
   const pixels=await p.locator('canvas').screenshot({path:out+'/'+name+'.png'})
   const {data}=await (await import('sharp')).default(pixels).resize(200).removeAlpha().raw().toBuffer({resolveWithObject:true})
   let dark=0,blue=0
   for(let j=0;j<data.length;j+=3){if(data[j]<85&&data[j+1]<85)dark++;if(data[j+2]-data[j]>102)blue++}
   samples.push({dark,blue})
 }
 await sample('porcelain')
 // Measure the actual frame, including the effect of renderTarget resolution and CSS offsets.
 const rgb=async name=>{
   const shot=await p.locator('canvas').screenshot({path:out+'/'+name+'.png'})
   return (await import('sharp')).default(shot).removeAlpha().raw().toBuffer()
 }
 const blank=await rgb('white')
 const focus=[259,320]
 function differences(buf){
   const bins=[0,0,0,0]
   for(let k=0;k<buf.length;k+=3){
      if(Math.max(...[0,1,2].map(c=>Math.abs(buf[k+c]-blank[k+c])))<8)continue
      const r=Math.hypot(k/3%540-focus[0],Math.floor(k/1620)-focus[1])
      bins[r<40?0:r<90?1:r<175?2:3]++
   }
   return bins
 }
 await p.mouse.move(focus[0],focus[1]+66)
 await p.waitForTimeout(680)
 const diff=differences(await rgb('hover'))
 console.log('Local changes from inner to outer',diff)
 assert(diff[0]>3200&&diff[1]>2000&&diff[2]>300&&diff[3]<10)
 await p.mouse.move(25,12)
 await p.waitForTimeout(650)
 const restored=differences(await rgb('restored')).reduce((a,b)=>a+b,0)
 // Allow less than 0.003% isolated differences from GPU multisampling.
 console.log('Residual pixels',restored)
 assert(restored<10)
 await p.mouse.move(160,716)
 await p.waitForTimeout(650)
 const moved=differences(await rgb('shoulder'))
 assert(moved[0]+moved[1]<10&&moved[3]>5000)
 await p.getByRole('button',{name:'显现材质'}).click({timeout:2000})
 await p.waitForTimeout(1250)
 await sample('transfer')
 await p.waitForTimeout(1730)
 await sample('finished')
 console.log(samples)
 assert(samples[1].blue>samples[0].blue+20)
 assert(samples[0].dark<samples[1].dark && samples[1].dark<samples[2].dark)
 await p.keyboard.press('h')
 await p.mouse.click(220,445)
 assert.equal(await p.locator('body').getAttribute('data-mode'),'follow')
 await p.keyboard.press('h')
 await p.mouse.move(230,400);await p.mouse.down()
 await p.mouse.move(310,430,{steps:5});await p.mouse.up()
 assert.equal(await p.locator('body').getAttribute('data-mode'),'free')
 await p.keyboard.press('Escape')
 await p.click('#compare')
 assert(!await p.locator('#clean').isVisible())
 await p.click('#follow')
 for(const [width,height] of [[844,390],[740,380],[480,360],[375,320]]){
   await p.setViewportSize({width,height})
   const ok=await p.evaluate(()=>{
     const [brand,nav,tools]=['.brand','nav','.tools'].map(s=>document.querySelector(s).getBoundingClientRect())
     return brand.width>0&&(nav.top>=brand.bottom||nav.left>=brand.right&&nav.right<=tools.left)
   })
   console.log('landscape',width,ok)
   assert(ok)
   await p.locator('#coat').click({timeout:2000})
   await p.locator('#edit').click({timeout:2000})
   await p.locator('#close').click({timeout:2000})
 }
 await p.setViewportSize({width:390,height:844})
 await open('index')
 for(const width of [320,375,390,430,512,560,740,844,1024,1440]){
   await p.setViewportSize({width,height:844})
   const gaps=await p.evaluate(()=>{
     const [brand,nav,actions]=['.brand','#destinations','.actions'].map(s=>document.querySelector(s).getBoundingClientRect())
     return [nav.left-brand.right,actions.left-nav.right].map(Math.floor)
   })
   console.log('workshop gaps',width,gaps)
   if(width===390)await p.screenshot({path:out+'/workshop-mobile.png'})
   assert(gaps.every(n=>n>=0))
 }
 await p.screenshot({path:out+'/workshop.png'})
 assert.deepEqual(errors,[])
}finally{await browser.close()}

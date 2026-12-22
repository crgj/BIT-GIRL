const {chromium}=require('../web/node_modules/playwright-core')
const {pathToFileURL}=require('node:url')
const path=require('node:path')
const assert=require('node:assert/strict')
;(async()=>{
 const b=await chromium.launch({channel:'msedge',headless:true})
 try{
 const p=await b.newPage({viewport:{width:1440,height:990}})
 const errors=[]
 p.on('pageerror',e=>errors.push(e.message))
 await p.goto(pathToFileURL(path.resolve('装配监控.html')).href)
 const player=p.locator('video')
 assert.equal(await player.count(),1)
 p.setDefaultTimeout(8500)
 await p.waitForFunction(()=>document.querySelector('video').readyState>=2)
 const spec=await player.evaluate(v=>[v.duration,v.videoWidth,v.videoHeight])
 assert.deepEqual(spec,[12,1080,1350])
 const cuts=require('./checks/film_cameras.json').cuts
 assert.equal(cuts.length,5)
 for(const [i,[frame,label]] of cuts.entries()){
   const f=frame-1
   assert.equal(await p.locator('#angles button').nth(i).textContent(),label.split('/').at(-1).trim())
   await p.locator('#angles button').nth(i).click()
   await p.waitForFunction(t=>{const v=document.querySelector('video');return !v.seeking&&!v.paused&&v.currentTime>t+.055&&v.currentTime<t+1.7},f/24)
 }
 await p.screenshot({path:'checks/film_player.png'})
 await p.setViewportSize({width:390,height:844})
 assert(await p.evaluate(()=>document.documentElement.scrollWidth<=window.innerWidth))
 assert.deepEqual(errors,[])
 console.log('Decoded 12s at 1080x1350, five seek points playable, mobile width OK')
 }finally{await b.close()}
})().catch(e=>{console.error(e);process.exitCode=1})

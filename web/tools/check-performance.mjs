import {chromium} from 'playwright-core'
import {pathToFileURL} from 'node:url'
import {resolve} from 'node:path'
import assert from 'node:assert/strict'
import fs from 'node:fs'
const browser=await chromium.launch({channel:'msedge',headless:true})
const errors=[],report={}
try{
 fs.mkdirSync('checks/v4',{recursive:true})
 const p=await browser.newPage({viewport:{width:1440,height:934}})
 p.setDefaultTimeout(19000)
 p.on('pageerror',e=>errors.push(e.message))
 p.on('console',e=>{if(e.type()==='error')errors.push(e.text().slice(0,700))})
 const shot=async file=>{await p.waitForTimeout(260);await p.screenshot({path:'checks/v4/'+file+'.png'})}
 const click=selector=>p.locator(selector).click()
 await p.context().setOffline(true)
 await p.goto(pathToFileURL(resolve('motion.html')).href)
 assert.equal(await p.locator('#shots').count(),1)
 await p.locator('#loading').waitFor({state:'hidden'})
 assert.equal(await p.locator('#range').inputValue(),'0')
 await p.waitForFunction(()=>document.body.dataset.active==='detail')
 await shot('desktop')
 const canvas=p.locator('#viewport canvas')
 assert(await canvas.isVisible())
 const frame=()=>p.locator('#range').inputValue()
 const waitFrame=async value=>p.waitForFunction(x=>Number(document.querySelector('#range').value)!==Number(x),value)
 await click('#play');await waitFrame(await frame())
 report.playback=await p.evaluate(async()=>{
   const start=performance.now()
   const frames=[]
   while(performance.now()-start<1500){
    await new Promise(requestAnimationFrame)
    frames.push(document.querySelector('#range').value)
   }
   return {elapsed:performance.now()-start,paints:frames.length,distinct:new Set(frames).size}
 })
 await click('#play')
 for(const [i,first] of [0,52,112,154,214].entries()){
   await click('#shots button:nth-child('+(i+1)+')');assert.equal(Number(await frame()),first)
   await shot('cue'+i)
 }
 await click('#prev');assert.equal(Number(await frame()),154)
 await click('#next');assert.equal(Number(await frame()),214)
 await p.locator('#range').focus()
 await p.keyboard.press('ArrowRight');assert.equal(Number(await frame()),215)
 await p.selectOption('#quality','detail')
 await p.waitForFunction(()=>document.body.dataset.active==='detail')
 await click('#free')
 await click('[data-view=palm]');await shot('palm')
 await click('[data-view=face]');await shot('inspect')
 await click('#edit')
 await p.locator('[data-bone=head]').focus()
 await p.keyboard.press('ArrowRight')
 await click('[data-part=fibres]')
 await shot('edit')
 await click('#reset')
 await click('#close')
 await click('#shots button:nth-child(5)')
 await click('#compare')
 await p.waitForFunction(()=>document.querySelector('video').readyState>1)
 await click('#play')
 await p.waitForFunction(()=>!document.querySelector('video').paused)
 await p.waitForTimeout(980)
 await click('#play')
 report.skew=await p.evaluate(()=>Math.abs(document.querySelector('video').currentTime-document.querySelector('#range').value/24))
 assert(report.skew<.085)
 assert(Math.abs(await p.locator('#viewport').evaluate(e=>e.clientWidth/e.clientHeight)-.8)<.003)
 await shot('compare')
 await click('#follow')
 const download=p.waitForEvent('download')
 await click('#capture');const file=await download
 await file.saveAs('checks/v4/still.png')
 await p.setViewportSize({width:390,height:844});await shot('phone')
 assert.equal(await p.evaluate(()=>document.documentElement.scrollWidth),390)
 await click('#edit');await shot('phoneEdit');await click('#close')
 await p.setViewportSize({width:740,height:380});await shot('landscape')
 assert(await p.evaluate(()=>document.querySelector('nav').getBoundingClientRect().right<=document.querySelector('.tools').getBoundingClientRect().left))
 assert.deepEqual(errors,[])
 report.errors=errors
 fs.writeFileSync('checks/v4/player.json',JSON.stringify(report,null,2))
 console.log('PASS',report)
} finally{console.log('console errors',errors);await browser.close()}

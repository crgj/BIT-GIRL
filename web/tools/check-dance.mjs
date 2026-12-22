import {chromium} from 'playwright-core'
import {pathToFileURL} from 'node:url'
import path from 'node:path'
import assert from 'node:assert/strict'
import fs from 'node:fs'
const browser=await chromium.launch({headless:true,channel:'msedge'})
const errors=[]
const dir='checks/v4/live/'
fs.mkdirSync(dir,{recursive:true})
try{
 const p=await browser.newPage({viewport:{width:1440,height:900},offline:true})
 p.on('pageerror',e=>{errors.push(e.message);console.error(e.message)})
 p.on('console',e=>{if(e.type()==='error'){errors.push(e.text());console.error(e.text().slice(0,380))}})
 const snap=async name=>{await p.waitForTimeout(300);await p.screenshot({path:dir+name+'.png'});console.log(name)}
 await p.goto(pathToFileURL(path.resolve('index.html')).href)
 await p.locator('#loading').waitFor({state:'hidden'})
 await snap('studio')
 await p.click('#dance')
 await p.waitForFunction(()=>document.body.dataset.phrase==='0')
 await p.waitForTimeout(800)
 const jump=async phase=>p.locator('#scrub').evaluate((el,t)=>{el.value=t;el.dispatchEvent(new Event('input'))},phase)
 await jump(500);await snap('ballet')
 const all=await p.evaluate(async()=>{
    const seen=[]
    const paint=()=>new Promise(r=>requestAnimationFrame(r))
    for(const g of document.querySelectorAll('#genres button')){
       g.click()
       const tracks=[...document.querySelectorAll('[data-track]')].map(b=>b.dataset.track)
       for(const id of tracks){
          const el=document.querySelector('[data-track="'+id+'"]')
          el.click()
          for(let k=0;k<30;k++){
             await paint()
             if(document.body.dataset.phrase===id&&Number(document.querySelector('#scrub').value)>0)break
          }
          if(document.body.dataset.phrase!==id||Number(document.querySelector('#scrub').value)===0)throw Error('Play failed '+id)
          seen.push(document.querySelector('#playing').textContent)
       }
    }
    return seen
 })
 assert.equal(new Set(all).size,36)
 fs.writeFileSync(dir+'tracks.json',JSON.stringify(all,null,2))
 await p.click('#genres button:nth-child(6)')
 await p.click('[data-track="31"]')
 await p.waitForFunction(()=>document.body.dataset.phrase==='31')
 await jump(247);await snap('robot')
 await p.click('#nextDance');await p.waitForFunction(()=>document.body.dataset.phrase==='32')
 await p.click('#rate');assert.equal(await p.locator('#rate').textContent(),'1.25×')
 await jump(995)
 await p.click('#playDance')
 await p.waitForFunction(()=>document.body.dataset.phrase==='33')
 await p.click('#repeat');await jump(997);await p.click('#playDance')
 await p.waitForTimeout(500);assert.equal(await p.evaluate(()=>document.body.dataset.phrase),'33')
 await p.setViewportSize({width:390,height:844})
 await snap('phoneDance')
 await p.click('#assembly');await p.waitForFunction(()=>document.body.dataset.camera==='0')
 await snap('phoneHome')
 await p.setViewportSize({width:1440,height:900})
 await p.keyboard.press('9')
 await p.waitForFunction(()=>document.body.dataset.camera==='8')
 await snap('drone')
 await p.keyboard.press('r')
 await p.waitForFunction(()=>document.body.dataset.camera==='0')
 await p.locator('#tabs button').nth(2).click()
 await snap('settings')
 await p.getByLabel('无人机照明').uncheck()
 await p.click('#pause')
 await snap('frozen')
 assert.deepEqual(errors,[])
 console.log('Verified 36-track navigation, timeline, automatic transition, repeat and drone view.')
}finally{await browser.close()}

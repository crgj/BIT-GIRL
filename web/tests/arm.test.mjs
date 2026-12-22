import test from 'node:test'
import assert from 'node:assert/strict'
import {toolPath,state,step,command,cycle} from '../src/motion.js'
test('tool tracks the sternum socket and retracts on the calibrated 300 mm line',()=>{
 const s=state()
 assert.deepEqual(toolPath(s).at(-1).map(Math.round),[64,1679,159])
 const a=toolPath(s).at(-1)
 for(let k=0;k<=120;k++){
   s.retreat=k*2.5
   const p=toolPath(s).at(-1)
   assert.ok(Math.abs(Math.hypot(...p.map((v,j)=>v-a[j]))-s.retreat)<.08)
   assert.ok(Math.abs((p[1]-a[1])-.08*s.retreat)<.08)
 }
 s.retreat=0
 command(s,'retreat',300)
 for(let n=0;n<200;n++)step(s,1/60)
 assert.deepEqual(toolPath(s).at(-1).map(Math.round),[346,1703,258])
})
test('track motion clears the probe first, then returns to the work point',()=>{
 const s=state()
 command(s,'orbit',240)
 for(let n=0;n<480;n++){
  step(s,1/60)
  if(s.orbit>0){assert.equal(s.retreat,300);assert.equal(s.probe,490);assert.equal(s.tray,0)}
 }
 assert.equal(s.orbit,240)
 command(s,'retreat',0)
 for(let n=0;n<540;n++)step(s,1/60)
 assert.equal(s.orbit,0)
 assert.equal(s.retreat,0)
})
test('demo homes from a previous move and completes all travel before regripping',()=>{
 const s=state()
 command(s,'orbit',243)
 for(let j=0;j<400;j++)step(s,.02)
 assert.equal(s.orbit,243)
 cycle(s)
 let maxOrbit=0,maxTray=0,arrived=false
 for(let j=0;j<2250;j++){
   const prev=s.orbit
   step(s,.02)
   if(s.orbit!==prev&&s.orbit>0){assert.equal(s.probe,490);assert.equal(s.retreat,300)}
   if(s.tray!==0){assert.equal(s.orbit,0);assert.equal(s.retreat,300)}
   if(s.orbit===0&&s.retreat===0&&s.jaw===6)arrived=true
   if(s.orbit>250)assert.ok(arrived)
   maxOrbit=Math.max(maxOrbit,s.orbit);maxTray=Math.max(maxTray,s.tray)
 }
 assert.deepEqual([maxOrbit,maxTray,s.retreat,s.jaw,s.auto],[360,900,0,6,false])
})
test('manual offsets are cleared before returning from a custom pose',()=>{
 const s=state()
 command(s,'j1',20)
 for(let j=0;j<182;j++)step(s,.02)
 assert.equal(s.j1,15)
 command(s,'retreat',0)
 for(let j=0;j<200;j++){
   step(s,.02)
   if(s.j1)assert.equal(s.retreat,300)
 }
 assert.equal(s.retreat,0)
})
test('folded elbow stays within 900 mm and above 1580 mm through the service arc',()=>{
 const s=state();s.retreat=300;s.probe=490
 for(s.orbit=40;s.orbit<=320;s.orbit+=2){
    for(const [x,y,z] of toolPath(s).slice(2)){
       assert.ok(Math.hypot(x,z)<900)
       assert.ok(y>1580)
    }
 }
})

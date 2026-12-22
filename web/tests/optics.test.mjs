import test from 'node:test'
import assert from 'node:assert/strict'
import curves from '../assets/print.json' with {type:'json'}
import {shots} from '../src/plates.js'
import {limits} from '../src/motion.js'

test('tone response has no inverted channels, invalid codes or spatial coefficients',()=>{
 assert.equal(curves.length,256*4)
 for(const [i,pixel] of curves.entries()){
   assert.equal(pixel.length,4)
   assert.equal(pixel[3],255)
   for(const [k,v] of pixel.entries()){
     assert.ok(Number.isInteger(v)&&v>=0&&v<=255)
     if(i%256)assert.ok(v>=curves[i-1][k])
   }
 }
})
test('all four registration lenses and robot poses can be reached from the viewer',()=>{
 assert.equal(Object.keys(shots).length,4)
 for(const [pos,at,fov,turn,nod] of Object.values(shots)){
   const d=Math.hypot(...pos.map((v,i)=>v-at[i]))
   assert.ok(d>160&&d<5800)
   assert.ok(fov>0&&fov<90)
   assert.ok(turn>=limits.turn[0]&&turn<=limits.turn[1])
   assert.ok(nod>=limits.nod[0]&&nod<=limits.nod[1])
 }
})

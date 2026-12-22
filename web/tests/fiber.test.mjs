import test from 'node:test'
import assert from 'node:assert/strict'
import {solveSpan,flexGuides} from '../src/flex.js'
test('a longer supply length sags more and keeps both ends pinned',()=>{
 const loose=solveSpan([0,0,0],[200,0,0],220,22)
 const tight=solveSpan([0,0,0],[200,0,0],201,22)
 assert.deepEqual(loose[0],[0,0,0]);assert.deepEqual(loose.at(-1),[200,0,0])
 assert.ok(loose[11][1]<tight[11][1]-18)
 assert.ok(Math.abs(loose.slice(1).reduce((a,p,i)=>a+Math.hypot(...p.map((x,j)=>x-loose[i][j])),0)-220)<.05)
})
test('a moving supply line remains seated at every guide',()=>{
 const points=[[0,1,2],[100,40,70],[150,88,90],[205,170,110]]
 const a=flexGuides(points,2,75,100),b=flexGuides(points,3,75,100)
 for(const [j,p] of points.entries()){
   assert.deepEqual(a[6*j],p)
   if(j)assert.notDeepEqual(a[6*j-3],b[6*j-3])
 }
 assert.deepEqual(flexGuides(points,1,88,0),flexGuides(points,2,88,0))
})

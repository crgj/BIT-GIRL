import assert from 'node:assert/strict'
import test from 'node:test'
import {torsoPoint} from '../src/silhouette.js'
test('rest shape preserves vertical ordering and the relocated shoulder and sternum datums',()=>{
 for(let y=1250;y<1800;y++)assert.ok(torsoPoint(120,y+1,89)[1]>torsoPoint(120,y,89)[1])
 const p=torsoPoint(160,1780,140)
 assert.ok(Math.hypot(p[0]-160,p[1]-1802,p[2]-140)<3)
 const [x,y,z]=torsoPoint(0,1679,139)
 assert.ok(Math.hypot(x,y-1679,z-157)<14,'the breast fan must seat within the socket radius')
 assert.ok(torsoPoint(90,1497,65)[0]<81)
})

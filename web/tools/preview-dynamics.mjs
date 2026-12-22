// Exercise both effects with the camera and pose held constant, then render two dance phrases.
import {chromium} from 'playwright-core'
import {build} from 'esbuild'
import {spawnSync} from 'node:child_process'
import fs from 'node:fs'
import path from 'node:path'
import {pathToFileURL} from 'node:url'
import sharp from 'sharp'
import assert from 'node:assert/strict'
const dir='checks/v4/live',folder=dir+'/frames'
fs.mkdirSync(folder,{recursive:true})
const source=`
import {Studio} from './src/performance/studio.js'
import scene from './assets/v4/scene.json'
import {poseAt,repertoire} from './src/dance.js'
const stage=new Studio(document.body,scene)
window.load=async()=>{
 await stage.open()
 stage.attach('detail',await stage.level('detail'))
 stage.setLevel('detail')
 stage.view('front')
}
window.grab=(shot,t,flow=t,sway=t)=>{
 const dance=shot>=2
 const pos=dance?[0,-.02,.652]:shot===0?[-.054,.001,.817]:[0,-.097,.586]
 const angle=dance?-.32+.14*Math.sin(t):shot===0?-1.06:-.24
 const height=dance?1.57:shot===0?.145:.196
 const radius=height*.5/Math.tan(stage.cam.fov*Math.PI/360)
 stage.cam.position.set(pos[0]+radius*Math.sin(angle),pos[1]-radius*Math.cos(angle),pos[2]+(dance?.12:.03)*radius)
 stage.orbit.target.set(...pos);stage.orbit.update()
 stage.fibreTime=sway
 stage.liquidTime=flow
 stage.rig.edits=dance?poseAt(stage.rig,repertoire[shot===2?2:31],t):new Map()
 stage.render(0,true)
 return stage.gl.domElement.toDataURL('image/jpeg',.95).split(',')[1]
}`
const js=(await build({stdin:{contents:source,resolveDir:process.cwd()},bundle:true,write:false,minify:true})).outputFiles[0]
const pageFile=dir+'/render.html'
fs.writeFileSync(pageFile,'<!doctype html><base href="../../../"><body style="width:640px;height:400px;margin:0"><script>'+js.text.replaceAll(/<\/script/gi,'<\\/script')+'</script></body>')
const b=await chromium.launch({channel:'msedge',headless:true})
try{
 const p=await b.newPage({viewport:{width:640,height:400},offline:true})
 p.on('console',e=>{if(e.type()==='error')console.log(e.text().slice(0,380))})
 await p.goto(pathToFileURL(path.resolve(pageFile)).href)
 await p.evaluate(()=>window.load())
 const grab=async(...args)=>Buffer.from(await p.evaluate(args=>window.grab(...args),args),'base64')
 const diff=async(a,b)=>{
   const data=await Promise.all([a,b].map(v=>sharp(v).raw().toBuffer()))
   let changed=0
   for(let i=0;i<data[0].length;i+=3)if(Math.abs(data[0][i+1]-data[1][i+1])>14)changed++
   return changed
 }
 const flow=await diff(await grab(0,0,0,0),await grab(0,0,.31,0))
 const flex=await diff(await grab(1,0,0,0),await grab(1,0,0,.55))
 console.log({flow,flex});assert(flow>500&&flex>1000)
 let index=0
 for(const [shot,len] of [48,48,96,96].entries()){
   for(let i=0;i<len;i++){
     const buf=await grab(shot,i/24)
     fs.writeFileSync(folder+'/'+String(index).padStart(4,'0')+'.jpg',buf)
     index++
   }
   console.log('rendered',index)
 }
}finally{await b.close()}
const r=spawnSync('ffmpeg',['-v','error','-y','-framerate','24','-i',folder+'/%04d.jpg','-vf','format=yuv420p','-vcodec','libx264','-crf','15','-threads','6','-movflags','+faststart',dir+'/BL01_dynamics.mp4'],{stdio:'inherit'})
assert.equal(r.status,0)

import {test} from 'node:test'
import assert from 'node:assert/strict'
import {spawn} from 'node:child_process'
import {once} from 'node:events'
test('local web server delivers two scenes and byte-range seeking without exposing sources',async t=>{
 const proc=spawn(process.execPath,['tools/serve.mjs'],{env:{...process.env,PORT:0}})
 t.after(()=>proc.kill())
 const [stdout]=await once(proc.stdout,'data')
 const base=stdout.toString().trim()
 for(const path of ['/','/workshop.html','/motion.html','/assets/v4/motion.js','/assets/v4/detail.js','/assets/v4/take.js','/assets/crest.svg']){
   assert.equal((await fetch(base+path,{method:'HEAD'})).status,200,path)
 }
 const video=base+'/assets/v4/BL01.mp4'
 const chunk=await fetch(video,{headers:{range:'bytes=4-7'}})
 assert.equal(chunk.status,206)
 assert.equal(await chunk.text(),'ftyp')
 assert.equal((await fetch(video,{headers:{range:'bytes=999999999-'}})).status,416)
 assert.equal((await fetch(base+'/src/main.js')).status,404)
})

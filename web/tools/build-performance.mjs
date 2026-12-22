import {build} from 'esbuild'
import fs from 'node:fs/promises'
import sharp from 'sharp'
const root='src/performance'
const html=(await fs.readFile(root+'/page.html','utf8')).trim()
const css=(await fs.readFile(root+'/style.css','utf8')).trim()
const {outputFiles}=await build({entryPoints:[root+'/app.js'],bundle:true,write:false,minify:true,format:'iife',target:'es2022'})
const page=html.replace('/*CSS*/',()=>css).replace('/*JS*/',()=>outputFiles[0].text.replaceAll(/<\/script/gi,'<\\/script'))
await fs.writeFile('motion.html',page)
if(process.argv.includes('--stills')){
 const frames=['0024','0082','0134','0185','0281']
 for(const [i,f] of frames.entries()){
   await sharp('../BL01_Rig/cache/film/'+f+'.png').resize(560).webp({quality:92}).toFile('assets/v4/cue'+i+'.webp')
 }
}
console.log('Three.js BL-01 V4 motion.html ready')

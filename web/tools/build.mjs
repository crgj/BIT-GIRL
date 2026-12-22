import { build } from 'esbuild'
import sharp from 'sharp'
import fs from 'node:fs/promises'
const tune=process.argv.includes('--calibrate')
const root='src'
const plateInit=(await fs.readFile('tools/plate-init.txt','utf8')).replace('let counter=0',()=>tune?`
 window.examine=pose=>{
   shots[plate]=pose
   configurePlate(plate,cam,controls,s,renderer)
   robot.update(s)
   for(const o of walls)o.visible=o.userData.wall(cam.position)
   render(cam.position.distanceTo(controls.target),s)
   return renderer.domElement.toDataURL().split(',')[1]
 }
 let counter=0`:'let counter=0')
const main=(await fs.readFile(root+'/main.js','utf8')).trim().replace(/robot\.ready\.then\(\(\)=>requestAnimationFrame\(tick\)\)$/,()=>plateInit)
const assets={}
for(const name of await fs.readdir('assets')){
 if(!/\.(webp|png)$/.test(name))continue
 const [key,ext]=name.split('.')
 assets[key]='data:image/'+ext+';base64,'+(await fs.readFile('assets/'+name)).toString('base64')
}
for(const [i,name] of (await fs.readdir('references')).filter(x=>x.endsWith('.png')).sort().entries()){
 const data=await sharp('references/'+name).webp({quality:94}).toBuffer()
 assets['ref'+i]='data:image/webp;base64,'+data.toString('base64')
}
const {outputFiles}=await build({stdin:{contents:main,resolveDir:process.cwd()+'/'+root,loader:'js'},bundle:true,write:false,minify:true,format:'iife',target:'es2022',loader:{'.obj':'text'},
 plugins:[{name:'embed-local-assets',setup(b){
   b.onResolve({filter:/^\.\.\/assets\//},({path})=>({path:process.cwd()+'/'+path.slice(3)}))
   b.onResolve({filter:/^\.\/plates\.js$/},()=>({path:process.cwd()+'/src/plates.js'}))
   b.onResolve({filter:/^project-assets$/},()=>({path:'assets',namespace:'local'}))
   b.onLoad({filter:/.*/,namespace:'local'},()=>({contents:'export default '+JSON.stringify(assets)}))
 }}]})
const html=await fs.readFile('src/page.html','utf8'),css=(await fs.readFile('src/style.css','utf8'))+'\n'+await fs.readFile('src/workspace.css','utf8')
const out=html.replace('/*STYLE*/',()=>css).replace('<!--MARK-->',()=>assets.crest).replace('/*BUNDLE*/',()=>outputFiles[0].text.replaceAll(/<\/script/gi,'<\\/script'))
await fs.writeFile(tune?'checks/lenses.html':'workshop.html',out)
if(!tune)await fs.writeFile('index.html',out)
console.log('Workshop bundle',Math.round(out.length/1024),'KiB')

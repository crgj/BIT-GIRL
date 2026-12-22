// Build a scaled projection plate from the actual three orthographic renders.
// Uniform scale in both axes, with the front crown and pelvic base on the handbook datums.
const sharp=require('../web/node_modules/sharp')
const path=require('node:path')
const assert=require('node:assert/strict')
const fs=require('node:fs')
const at=file=>path.join(__dirname,'renders',file)
async function assemble(){
 const metric=JSON.parse(fs.readFileSync(path.join(__dirname,'checks/standard.json'),'utf8'))
 const rows=2048
 const pixelsPerMM=2*834/(metric.crown_after_mm-metric.pelvis_mm)
 const cameraCenter=62+(metric.crown_after_mm-553)*pixelsPerMM
 const cuts=[['正面',0,585,297],['侧面',585,951,750],['背面',951,1536,1245]]
 const layers=[]
 for(const [name,start,end,axis] of cuts){
    const source=sharp(at(name+'.png'))
    const m=await source.metadata()
    assert.equal(m.height,2112)
    assert.equal(m.depth,'ushort')
    const height=Math.round(1209*pixelsPerMM),width=Math.round(height*m.width/m.height)
    const left=Math.round(width/2-2*(axis-start)),top=Math.round(height/2-cameraCenter)
    const tile=await source.resize(width,height,{fit:'fill'}).extract({left,top,width:2*(end-start),height:rows}).png().toBuffer()
    layers.push({left:start*2,top:0,input:tile})
 }
 await sharp({create:{width:3072,height:rows,channels:3,background:'#dde0e6'}})
      .composite(layers).removeAlpha().png().toFile(at('BL01_彩色三视图.png'))
 console.log('3072 x 2048. Projected crown and pelvic base:',62,62+834*2)
}
assemble().catch(err=>{console.error(err);process.exitCode=1})

import sharp from 'sharp'
import fs from 'node:fs/promises'
const root='../设计规范/帝京理工-03-材質與細節'
for (const n of [1,2,3,4,5,6]){
  for(const mode of ['Color','NormalGL','Roughness',...(n===3?['Opacity']:[])]){
   const path=root+'/材質/M0'+n+'/'+mode+'.png'
   await sharp(path).resize(n===4?1024:512).webp({quality:91}).toFile('assets/m'+n+mode+'.webp')
  }
}
for(const [path,key] of [['校徽/圖形-夜光','crest'],['校徽/圖形-墨色','ink'],['头侧_墨色_BL-01','head'],['肩部_反白_BL-01','shoulder']]){
 const src=path.includes('/')?root+'/'+path:'../地下核心组装车间/08_机体标识/'+path
 await fs.copyFile(src+'.svg','assets/'+key+'.svg')
 await sharp(src+'.svg',{density:700}).resize(640).png().toFile('assets/'+key+'.png')
}
await fs.copyFile(root+'/材質/materials.json','assets/materials.json')

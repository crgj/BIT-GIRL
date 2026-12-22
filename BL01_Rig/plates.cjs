// Two album pages, in the 1440 by 960 point format of the workshop plates.
const {chromium}=require('../web/node_modules/playwright-core')
const {pathToFileURL}=require('node:url')
const path=require('node:path')
const src=path.resolve(__dirname,'../设计规范/白翎-BL01-戰姬設計規範')
const pages=[
 ['白模概念定稿','FORM','白模網格.png','正面與背面','以顱頂至骨盆底為基準。正面肌束匯向胸骨，背面在分節脊柱兩側交錯。','朝右側面','從額頭沿鼻尖讀至下頜。留出下巴與頸柱之間的空間，讓耳軸與後顱支架可見。','白模確定外形與分件。網格線提示曲面走向，實際布線依關節變形調整。'],
 ['彩色生成圖','MATERIAL','彩色生成圖.png','面甲與肌束','面甲呈珠白硬質光澤。乳白肌束沿白模的寬帶分成細絲，在交疊處保留透光感。','碳纖與管路','肩殼、掌背與髖殼露出深色斜紋。藍光留在管芯，管壁和扣件各有一層窄反光。','彩色生成圖作為材質與光澤參考。若兩圖的局部輪廓有出入，以白模概念定稿為準。']
]
const sheet=([title,key,img,a,b,c,d,caption],i)=>`<section>
<header><img src="../字樣/帝京理工.svg" alt="帝京理工">數字生命研究所　 /　 仿生界面工程中心 <em>B4-01　 /　 ${key}　 /　 ${10+i}</em></header>
<main><article><strong>BL-01</strong><h1>白翎</h1><h2>${title}</h2><h3>${a}</h3><p>${b}</p><h3>${c}</h3><p>${d}</p><small>1536 × 1024　 /　 PNG</small></article><img src="原圖/${img}"></main>
<footer>${caption}<em>B4　 /　 01</em></footer></section>`
const template=`<!doctype html><html lang="zh-Hant"><meta charset="utf-8"><title>白翎　BL-01</title><style>
@page{size:1440pt 960pt;margin:0}*{box-sizing:border-box}body{margin:0;font:16pt "Microsoft JhengHei";color:#fafbfc}
section{width:1440pt;height:960pt;padding:0 52pt;background:#0c131a;break-inside:avoid}
section+section{break-before:page}
header,footer{display:flex;align-items:center;color:#adbfca;position:relative}
header{height:78pt;padding-top:9pt;border-bottom:1pt solid #32424e;font-weight:700}
header:after{content:"";background:#f47753;position:absolute;height:4pt;width:39pt;left:0;bottom:-2pt}
header img{width:109pt;margin-right:35pt;filter:brightness(0) invert(1)}
em,small,strong{font:17pt Consolas;letter-spacing:.4pt;margin-left:auto}
main{display:flex;align-items:center;gap:34pt;height:817pt}
article{position:relative;width:222pt;height:720pt}main img{width:1080pt;height:720pt}
strong{color:#f47753;font-size:22pt;letter-spacing:1pt}h1{font-size:51pt;margin:8pt 0 0;letter-spacing:4pt}h2{font-size:26pt;margin:7pt 0 55pt}
h3{border-top:1pt solid #32424e;padding-top:16pt;margin:0 0 10pt;font-size:19pt}p{margin:0 0 30pt;color:#c1cfd8;line-height:1.69;font-size:16pt}
small{position:absolute;bottom:0;left:0;font-size:14pt;color:#adbfca}
footer{height:65pt;border-top:1pt solid #32424e}</style>${pages.map(sheet).join('')}</html>`
async function printAlbum(){
 const browser=await chromium.launch({headless:true,channel:'msedge'})
 try{
  const p=await browser.newPage()
  await p.goto(pathToFileURL(path.join(src,'設計規範.html')).href)
  await p.setContent(template)
  await p.emulateMedia({media:'print'})
  await p.evaluate(async()=>{
    await document.fonts.ready
    await Promise.all([...document.images].map(i=>i.decode()))
    for(const a of document.querySelectorAll('article')){
      if(a.querySelector('small').getBoundingClientRect().top < a.querySelector('p:last-of-type').getBoundingClientRect().bottom)throw Error('caption overflow')
    }
  })
  await p.pdf({path:path.join(__dirname,'cache/plates.pdf'),preferCSSPageSize:true,printBackground:true})
 }finally{await browser.close()}
}
printAlbum().catch(e=>{console.error(e);process.exitCode=1})

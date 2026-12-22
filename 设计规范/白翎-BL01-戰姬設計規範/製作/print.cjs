/* Generate the four print sheets from the same local HTML, without machine-specific file links. */
const {chromium}=require('playwright')
const {pathToFileURL}=require('node:url')
const path=require('node:path')
const fs=require('node:fs')
const root=path.resolve(__dirname,'..')
;(async()=>{
  const browser=await chromium.launch({headless:true,channel:process.env.BROWSER||'msedge'})
  try{
    const page=await browser.newPage()
    const errors=[]
    page.on('requestfailed',r=>errors.push(r.url()))
    page.on('pageerror',e=>errors.push(String(e)))
    await page.goto(pathToFileURL(path.join(root,'設計規範.html')).href)
    await page.emulateMedia({media:'print'})
    await page.evaluate(async()=>{
      for(const a of document.links) a.removeAttribute('target')
      document.querySelectorAll('a').forEach(a=>a.removeAttribute('href'))
      await document.fonts.ready
      await Promise.all([...document.images].map(i=>i.decode()))
      if(document.querySelectorAll('#study article').length!==6)throw Error("Missing details")
      if(document.querySelectorAll('#samples figure').length!==5)throw Error("Missing swatches")
    })
    if(errors.length)throw Error(errors.join('\n'))
    const output=await page.pdf({preferCSSPageSize:true,printBackground:true,outline:true,tagged:true})
    const target=path.join(root,'白翎 BL-01｜戰姬設計規範.pdf')
    fs.writeFileSync(target,output)
    console.log('Saved',target,output.length,'bytes')
  }finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1})

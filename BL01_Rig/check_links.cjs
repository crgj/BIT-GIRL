const {chromium}=require('../web/node_modules/playwright-core')
const {pathToFileURL,fileURLToPath}=require('node:url')
const path=require('node:path')
const fs=require('node:fs')
const assert=require('node:assert/strict')
const local=f=>pathToFileURL(path.resolve(__dirname,'..',f)).href
;(async()=>{
  const b=await chromium.launch({headless:true,channel:'msedge'})
  try {
    const p=await b.newPage()
    const errors=[]
    p.on('requestfailed',r=>errors.push(r.url()))
    p.on('pageerror',e=>errors.push(String(e)))
    await p.goto(local('地下核心组装车间/繭室_白翎_BL-01.html'))
    const pdf=await p.locator('header a[href*="#page=10"]').evaluate(a=>a.href)
    assert(fs.existsSync(fileURLToPath(pdf)))
    await p.locator('header a[href*="設計規範.html"]').click()
    await p.waitForSelector('#split')
    for(const w of [1440,390]){
      await p.setViewportSize({width:w,height:900})
      for(const name of ['線稿','彩圖','對照','側面','背面','正面','三視圖']){
        await p.getByRole('button',{name,exact:true}).click()
      }
      assert.equal(await p.evaluate(()=>document.documentElement.scrollWidth-innerWidth),0)
    }
    assert.deepEqual(errors,[])
    console.log('Workshop chapter, book, originals, responsive comparison views verified')
  }finally{await b.close()}
})().catch(error=>{console.error(error);process.exitCode=1})

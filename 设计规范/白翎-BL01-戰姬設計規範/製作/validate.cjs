const {chromium}=require("playwright")
const assert=require("node:assert/strict")
const fs=require("node:fs")
const path=require("node:path")
const {pathToFileURL,fileURLToPath}=require("node:url")
const file=path.resolve(__dirname,"../設計規範.html")
async function check(p) {
  const errors=[]
  p.on("pageerror",e=>errors.push(String(e)))
  p.on("requestfailed",r=>errors.push(r.url()))
  await p.goto(pathToFileURL(file).href)
  const press=name=>p.getByRole("button",{name,exact:true}).click()
  const range=p.getByRole("slider")
  await press("側面")
  assert.ok((await range.boundingBox()).width>180,"The active comparison pane must remain visible")
  await press("線稿")
  assert.equal(await range.inputValue(),"100")
  await press("彩圖")
  assert.equal(await range.inputValue(),"0")
  await press("對照")
  await range.focus()
  await p.keyboard.press("ArrowRight")
  assert.equal(await range.inputValue(),"51")
  await press("背面")
  await press("正面")
  await press("三視圖")
  await press("比例線")
  assert.equal(await p.getByRole("button",{name:"比例線"}).getAttribute("aria-pressed"),"true")
  for (const name of ["面甲與枕架","胸骨與肌束","頸背與脊柱","肩肘與管路","骨盆與收束","腕部與手指"]){
    await press(name)
    const row=p.locator("#study article:visible")
    assert.equal(await row.count(),1)
    assert.equal(await row.locator("h3").innerText(),name)
    assert.equal(await row.locator("svg").count(),2)
  }
  for(const link of await p.locator("a").evaluateAll(els=>els.map(a=>a.href))) {
    assert.ok(link.startsWith('file:') && fs.existsSync(fileURLToPath(link)),link)
  }
  for (const w of [1440,884,390,320]){
    await p.setViewportSize({width:w,height:836})
    await p.evaluate(async()=>{await document.fonts.ready;await Promise.all([...document.images].map(i=>i.decode()))})
    assert.equal(await p.evaluate(()=>document.documentElement.scrollWidth-innerWidth),0,"overflow "+w)
  }
  await p.setViewportSize({width:1280,height:860})
  await p.goto(pathToFileURL(path.resolve(__dirname,'../../帝京理工-03-材質與細節/圖錄.html')).href)
  await p.getByRole("link",{name:"白翎 BL-01",exact:true}).click()
  await p.waitForURL(pathToFileURL(file).href)
  await press("側面")
  assert.equal(await p.locator(".flank svg:visible").count(),4)
  assert.deepEqual(errors,[])
  console.log("Original pair, four views, keyboard slider, guidelines and local resources OK.")
}
;(async()=>{
 const b=await chromium.launch({channel:process.env.BROWSER || "msedge",headless:true})
 try{await check(await b.newPage())}finally{await b.close()}
})().catch(e=>{console.error(e);process.exitCode=1})

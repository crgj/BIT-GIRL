const fs=require('fs'),vm=require('vm'),assert=require('assert')
const src=fs.readFileSync(require('path').join(__dirname,'背挂工位_回程校核.html'),'utf8').split('<script>')[1].split('</script>')[0]
let els={}
vm.runInNewContext(src,{document:{getElementById:id=>els[id]??={value:id=="rot"?236:91,setAttribute(){}}}})
const log=()=>console.log(els.stage.textContent,els.gap.textContent)
log();els.short.onclick();log();assert(els.gap.textContent.includes('-28.0'))
const ok=()=>{for(let id of ['topview','side','front'])assert(!/NaN|undefined|(?:width|height)="-/.test(els[id].innerHTML));return els.status.className==='status'}
els.long.onclick()
for(let t=0;t<=150;t++){els.bar.value=t;els.bar.oninput();assert(ok())}
els.up.onclick();log();assert(!ok())
let conflicts=[]
for(let t=0;t<=360;t++){els.rot.value=t;els.rot.oninput();if(!ok())conflicts.push(t)}
assert.deepStrictEqual(conflicts,Array.from({length:45},(_,i)=>i+226))
els.park.onclick();log()
for(let t=0;t<=360;t++){els.rot.value=t;els.rot.oninput();assert(ok())}
els.start.onclick();log()
assert(els.gap.textContent.includes('26.8'))
console.log("151 path positions and 2 x 361 orbit samples passed.")

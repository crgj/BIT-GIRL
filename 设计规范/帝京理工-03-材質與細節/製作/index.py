"""Encode local filenames once so the catalogue also opens over file://."""
from pathlib import Path
import json
ROOT=Path(__file__).resolve().parents[1]
def build():
    js=ROOT/'元件/index.json'
    data=js.read_text('utf8')
    plates=[]
    for d in json.loads((ROOT/'材質/materials.json').read_text('utf8')):
        k=d['id']
        fields=[('Color','底色'),('Roughness','粗糙度'),('NormalGL','法線'),('Height','高度')]
        if d['extra']:fields.append(('Opacity','遮罩'))
        links=''.join(f'<a href="材質/{k}/{suffix}.png" download="{k}-{suffix}.png">{title}</a>' for suffix,title in fields)
        plates.append(f'''<article><a href="應用/樣片/{k}.png"><img src="應用/樣片/{k}.png" alt="{d["name"]}"></a>
        <h3><i>{k}</i> {d['name']}<small>{d['repeat_mm']} mm</small></h3><div class="links">{links}</div></article>''')
    html=PAGE.replace('@DECALS',data).replace('@PLATES',''.join(plates))
    (ROOT/'圖錄.html').write_text(html,encoding='utf8')
PAGE=r'''<!doctype html>
<html lang="zh-Hant"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>帝京理工大學　校徽與材質</title>
<style>
@font-face{font-family:DIT;src:url('字型/DijingRelayTC-SemiBold.ttf')}
*{box-sizing:border-box}html{scroll-padding-top:1rem}
body{margin:auto;max-width:1880px;background:#0c1015;color:#fbfcfd;font:15px/1.5 'Microsoft JhengHei',sans-serif}
header,nav,section,.links,footer,figure{display:flex;align-items:center;gap:1.4em}
header,section,footer{padding:22px 4%;justify-content:space-between;flex-wrap:wrap}
header{border-bottom:1px solid #303944}header img{width:228px}a{color:inherit;text-decoration:none}a:hover{color:#91c4ff}
button{color:#aab4c4;background:transparent;padding:5px 0;border:none;border-bottom:1px solid transparent;font:inherit;cursor:pointer}
button:hover,button[aria-pressed=true]{border-color:#91c4ff;color:#fff}
nav,.links{gap:1.5em;flex-wrap:wrap}
i,h1,h2,small{font:normal 1em/1.3 DIT,sans-serif;letter-spacing:.06em}
h1,h2{font-size:clamp(24px,3.4vw,62px);margin:0}h3{font-weight:500;font-size:1em;letter-spacing:.05em;margin:18px 0 9px}i{color:#91c4ff;margin-right:14px}
img{max-width:100%;display:block}
figure{margin:0;align-items:stretch;gap:0;border-bottom:1px solid #303944}
#art{width:44%;display:grid;place-items:center}#art img{width:63%;max-height:75%}#art img[alt^="橫式"]{width:85%}
#photo{width:56%;object-fit:cover;cursor:pointer}
#crestMenu{padding:23px 4% 28px;gap:1em 3em;border-bottom:1px solid #303944}
section.title{padding-top:5.5vw;padding-bottom:2.8vw;align-items:baseline}
.title span,small,footer,.links{font-size:.93em;color:#becad9}
small{float:right;line-height:1.65}
.links{gap:1.4em}#crestMenu .links,.links a{letter-spacing:.05em}#crestMenu .links{color:#91c4ff}
.grid{margin:0 4%;display:grid;grid-template-columns:repeat(3,1fr);gap:40px 1.5vw}
.plate{display:grid;place-items:center;aspect-ratio:2.1/1;background:#171e26}
.plate img{width:75%;height:75%;object-fit:contain;min-height:0}
.plate:has(img[alt^="K"]){grid-template-columns:100%;grid-template-rows:100%}
.light{background:#e7ebef}
article {min-width:0}article .plate{grid-template-columns:100%;grid-template-rows:100%}
footer{margin-top:6%;border-top:1px solid #38424d}
@media(max-width:820px){.grid{grid-template-columns:repeat(2,1fr);gap:25px 15px}header img{width:194px}body{font-size:14px}nav,.links{gap:1em}}
@media(max-width:660px){figure{display:block}#art,#photo{width:100%;aspect-ratio:3/2}#art img{width:54%}section.title{padding-block:36px 20px}#tiles{grid-template-columns:1fr}.title span{display:block;margin-top:5px}header{padding-block:15px;gap:12px}#crestMenu{gap:12px}small{font-size:12px}i{margin-right:4px}.plate{aspect-ratio:1.5}#details h3{font-size:13px}}
</style>
<header><a href="#seal"><img alt="帝京理工大學" src="校徽/橫式-夜光.svg"></a><nav><a href="../白翎-BL01-戰姬設計規範/設計規範.html" style="color:#91c4ff">白翎 BL-01</a><a href="#seal">校徽</a><a href="#stock">材質</a><a href="#labels">機身元件</a><a href="帝京理工-材質.blend" download>Blender ↗</a></nav></header>
<main>
<figure id="seal"><div id="art"><img id="mark" src="校徽/正式-夜光.svg" alt="正式校徽"></div><img id="photo" src="應用/霜白.png" alt="霜白機身"></figure>
<section id="crestMenu"><nav id="shape" aria-label="校徽編排"></nav><nav id="ink" aria-label="校徽配色"></nav><nav id="finish" aria-label="機身配色"></nav><div class="links"><a id="vector" download>SVG ↓</a><a id="raster" download>PNG ↓</a></div></section>
<section class="title" id="stock"><h1>SURFACES</h1><span>表面材質　／　2048 × 2048　／　每格實際寬度</span></section>
<div class="grid" id="tiles">@PLATES</div>
<section class="title" id="labels"><h2>MARKINGS</h2><nav id="tone" aria-label="元件配色"></nav></section>
<div id="details" class="grid"></div>
</main><footer><span>帝京理工大學　／　識別系統　03</span><nav><a href="應用/元件一覽.png">元件一覽</a><a href="應用/校徽組合.png">校徽組合</a><a href="#seal">返回校徽 ↑</a></nav></footer>
<script>
const cards=@DECALS;
const get=id=>document.getElementById(id)
const state={}
function select(id,items,onChange){
 const nav=get(id)
 state[id]=items[0]
 for(const name of items){
  const button=document.createElement('button')
  button.textContent=name;button.setAttribute('aria-pressed',name===state[id])
  button.onclick=()=>{
   state[id]=name
   for(const el of nav.children)el.setAttribute('aria-pressed',el===button)
   onChange()
  }
  nav.append(button)
 }
}
function crest(){
 const name=state.shape+'-'+state.ink,src='校徽/'+name
 get('art').classList.toggle('light',['冰藍','墨色'].includes(state.ink))
 get('mark').src=src+'.svg';get('mark').alt=name
 get('vector').href=src+'.svg';get('raster').href=src+'.png'
}
function details(){
 get('details').replaceChildren()
 for(const {code,title} of cards){
  const path='元件/'+state.tone+'/'+code
  const el=document.createElement('article')
  el.innerHTML='<a class="plate '+(state.tone==='墨色'?'light':'')+'" href="'+path+'.svg"><img alt="'+code+' '+title+'" src="'+path+'.svg"></a><h3><i>'+code+'</i>'+title+'</h3><div class="links"><a download="'+code+'-'+state.tone+'.svg" href="'+path+'.svg">SVG ↓</a><a download="'+code+'-'+state.tone+'.png" href="'+path+'.png">PNG ↓</a></div>'
  get('details').append(el)
 }
}
select('shape',['正式','橫式','圖形'],crest)
select('ink',['夜光','冰藍','墨色','反白'],crest)
select('tone',['反白','墨色'],details)
select('finish',['霜白','石墨'],()=>{get('photo').src='應用/'+state.finish+'.png';get('photo').alt=state.finish+'機身'})
get('photo').onclick=()=>get('finish').children[state.finish==='霜白'?1:0].click()
crest();details()
</script></html>'''
if __name__=='__main__':build()

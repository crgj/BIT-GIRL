"""Produce a portable HTML view from 61 tool positions, 91 transfer samples and 361 track angles."""
from pathlib import Path
here=Path(__file__).resolve().parent
data=(here/'轨迹采样.json').read_text(encoding="utf8")
page="""<!doctype html><html lang=zh-CN><meta charset=utf-8><meta name=viewport content="width=device-width, initial-scale=1"><title>B4-01　背挂工位 | 回程校核</title>
<style>
*{box-sizing:border-box}body{margin:0;background:#10171c;color:#e5ecee;font:15px/1.6 "Microsoft YaHei",sans-serif}
main{width:min(1230px,94%);margin:2.6vh auto 32px}header,.controls,.scenes,.status{display:flex;align-items:center;gap:14px;justify-content:space-between;flex-wrap:wrap}
header{border-bottom:1px solid #42535c;padding-bottom:16px}h1{font-size:clamp(23px,2.7vw,35px);font-weight:500;margin:0}b{color:#76d2c9;font-size:13px;font-family:Consolas,monospace;letter-spacing:2px}small,footer{color:#acbec7;font-size:14px}
button{cursor:pointer;color:#c5d0d4;background:none;border:1px solid #536470;font:inherit;padding:7px 13px}
button[aria-pressed=true]{background:#bde8e2;color:#142425;border-color:#bde8e2}
button:hover{border-color:#d0e3e3}.scenes{display:grid;grid-template-columns:repeat(3,1fr);margin:16px 0;gap:14px}
section{background:#162128;padding:13px 12px 0;min-width:0}h2{font-size:16px;margin:0;font-weight:500}h2 em{float:right;font:14px Consolas;color:#8cb2c0}svg{width:100%;display:block}
.controls{margin:13px 0}input{flex:1;min-width:150px;accent-color:#71d4c8}.status{margin:15px 0 0;padding:12px 17px;border-left:4px solid #80decf;background:#1b2a31}.warn{border-color:#f18b63;background:#3c2925}.warn output{color:#ffad87}output{font-size:18px;color:#92e0d2}
footer{margin-top:17px;border-top:1px solid #3f4d56;padding-top:13px}.key span{margin-right:18px;display:inline-block}
@media(max-width:820px){.scenes{grid-template-columns:1fr}section{max-width:480px;margin:auto;width:100%}main{margin:15px auto}}
</style><main>
<header><div><b>DI • B4-01 &nbsp;/&nbsp; MOTION STUDY</b><h1>背挂工位　环轨换位与托盘回程</h1></div>
<div><button id=long aria-pressed=true>退让 300 mm</button> <button id=short aria-pressed=false>对照 160 mm</button></div></header>
<div class=controls><button id=start>肩部对位</button><input id=bar type=range value=91 min=0 max=150 step=1 aria-label="运动位置"><button id=mid>回程 310 mm</button><button id=end>前端卸件</button></div>
<div class=controls><button id=park aria-pressed=false>相机降下 490 mm</button><input id=rot type=range value=236 min=0 max=360 step=1 aria-label="环轨换位角度"><button id=up aria-pressed=false>相机保持升起</button></div>
<div class=status id=status><span id=stage></span><output id=gap></output></div>
<div class=scenes>
<section><h2>工位俯视 <em>X / Y</em></h2><svg id=topview viewBox="0 0 360 355"></svg></section>
<section><h2>从装载端看 <em>X / Z</em></h2><svg id=front viewBox="0 0 360 355"></svg></section>
<section><h2>从右侧看背架 <em>Y / Z</em></h2><svg id=side viewBox="0 0 360 355"></svg></section>
</div>
<div class=key><span style="color:#72d7cc">● 六轴臂中心线</span><span style="color:#f8c08d">● 夹指末端</span><span style="color:#a2bfd9">■ 托盘与背架</span><span>□ 机体包络</span><span style="color:#87b2d8">■ 两侧屏幕与灯杆</span><span style="color:#f4976d">● 干涉提示</span></div>
<p id=desc></p>
<footer>分别拖动上、下两个滑块，查看托盘回程和环轨换位。换位时托盘留在中心，夹指已退 300 mm。台面高 980 mm，指尖与机械骨盆分别高出台面 80 和 300 mm，环轨半径 920 mm。工位侧边预留 6 块屏幕和 8 根灯杆。<br>退臂、回程和换位分别按 5 mm、10 mm、1° 采样。退臂期间排除工具最前端 42 mm 的接触区。负值仅表示简化包络相交，不能用来推算实际穿入深度。图线宽度用于识别。未模拟飞行灯具、线管、臂体自碰、动态载荷与人员防护，结果仅供布景排查。</footer>
</main><script>
const D=__DATA__,get=id=>document.getElementById(id),bar=get('bar')
let limit=60,orbit=false,raised=false
const rot=get('rot')
function render(){
 const i=+bar.value,n=orbit?60:Math.min(i,limit),j=orbit?0:i-n,p=D.path[60-n],dy=-10*j
 const ang=+rot.value,theta=ang*Math.PI/180,C=Math.cos(theta),S=Math.sin(theta)
 const g=orbit?(raised?D.raised:D.revolve)[ang]:(i<limit?p.gap:(limit==60?D.shuttle:D.short)[j]),bad=g<=0
 for (const id of ['short','long','park','up'])get(id).setAttribute('aria-pressed',orbit?(id==(raised?'up':'park')):id==(limit===60?'long':'short'))
 get('stage').textContent=orbit?'环轨转过 '+ang+'°　｜　已退臂 300 mm　 ·　'+(raised?'相机升起':'相机已降下'):(i<limit?'夹指退让':j==90?'到达前端':'托盘回程')+'　｜　已退臂 '+(5*n)+' mm　 ·　托盘前移 '+(-dy)+' mm'
 get('status').className='status'+(bad?' warn':'')
 get('gap').textContent=bad?'包络相交　'+g.toFixed(1)+' mm':'简化模型间距　'+g.toFixed(1)+' mm'
 get('desc').textContent=orbit?(bad?'机械臂扫过左侧相机区域，简化包络发生干涉。点选「相机降下 490 mm」对照同一角度。':raised?'相机升起时，转过 226° 到 270° 的采样点出现干涉。':'左侧相机已降下。拖动角度滑块查看整圈，或将相机升起对比。'):(bad?'夹指仍留在机体上臂的行进路径内。切换到 300 mm 对比同一托盘位置。':i<limit?'平行夹爪沿肩部对位轴撤出，托盘保持定位。':'夹爪保持退让。机体和背架随托盘前移。选择 160 mm 对照，查看回程 310 mm 位置的干涉。')
 for(const [id,h,v,cx,cy] of [['topview',0,1,0,-215],['front',0,2,0,1300],['side',1,2,-215,1300]]){
 const scale=h===0?.103:.112
 const sx=x=>180+(x-cx)*scale, sy=y=>172-(y-cy)*scale
 let s=''
 function line(a,b,col,w,d=''){s+='<line x1="'+sx(a[h])+'" y1="'+sy(a[v])+'" x2="'+sx(b[h])+'" y2="'+sy(b[v])+'" stroke="'+col+'" stroke-width="'+w+'" stroke-linecap="round" stroke-dasharray="'+d+'"/>'}
 function box(lo,hi,col,edge){s+='<rect x="'+sx(lo[h])+'" y="'+sy(hi[v])+'" width="'+(hi[h]-lo[h])*scale+'" height="'+(hi[v]-lo[v])*scale+'" fill="'+col+'" stroke="'+edge+'" stroke-width=".9"/>'}
 function dot(a,col,r){s+='<circle cx="'+sx(a[h])+'" cy="'+sy(a[v])+'" r="'+r+'" fill="'+col+'" stroke="#14232b"/>'}
 function label(x,y,msg,color='#9eaeb7'){s+='<text x="'+x+'" y="'+y+'" text-anchor="middle" fill="'+color+'" font-size="12">'+msg+'</text>'}
 for(let k=-1000;k<=1000;k+=250)s+='<path d="M '+(180+k*scale)+' 14v316 M 18 '+(172+k*scale)+'h324" stroke="#26353d"/>'
 if(v===1){s+='<circle cx="'+sx(0)+'" cy="'+sy(0)+'" r="'+920*scale+'" fill="none" stroke="#78949d" stroke-width="3"/>';box([-1180,-1460,0],[1180,860,864],'none','#47616f');label(180,348,'↓ 前方装卸端');label(180,37,'后方检修侧')}
 else{line([-920,-920,2460],[920,920,2460],'#78949d',4);box([-1180,-1460,704],[1180,860,760],'#32444f','#536775');line([-1180,-1460,0],[1180,860,0],'#425966',1);for(const u of [-1,1]){line([u*414,-300+u*610,8],[u*794,-300+u*850,755],'#32444f',10);line([u*414,-300+u*610,8],[u*110,-300+u*426,755],'#32444f',10)};label(180,348,id==='side'?'← 装载端　　　　　　　　　后侧 →':'左侧观察　　　　　　　　　右侧执行')}
 for(const x of [-250,250])line([x,-1260,880],[x,300,880],'#567485',3)
 for(const [name,a,b] of D.static){
 const mast=name==='camera'||name==='stand',drop=orbit&&!raised&&mast?490:0
 const lamp=name.startsWith('light'),screen=name.startsWith('screen')
 box([a[0],a[1],a[2]-(name==='camera'?drop:0)],[b[0],b[1],b[2]-drop],lamp?'#b7d5eb88':screen?'#7199c431':bad&&mast&&orbit?'#a84c37':'#334957',mast?'#98b3bf':'#7096bd')
 }
 for(const [name,a,b] of D.boxes){
 if(id==='side' && (name.includes('hand') || name.startsWith('arm_')))continue
 const at=x=>[x[0],x[1]+dy,x[2]],mount=['carrier','backstay','sacral','dorsal'].includes(name)
 box(at(a),at(b),!orbit&&bad&&name=='arm_R'?'#b24b32':mount?'#476581':'#465360',mount?'#98badc':'#e6e8e7')}
 const P=orbit?p.xyz.map(([x,y,z])=>[C*x-S*y,S*x+C*y,z]):p.xyz
 if(!orbit)line(D.path[0].xyz[7],D.path[60].xyz[7],'#a4b4bb',1,'3 3')
 for(let k=0;k<7;k++)line(P[k],P[k+1],k===6?(bad?'#fc6641':'#f8c08d'):'#7bdbce',k<3?7:4)
 for(let k=0;k<7;k++)dot(P[k],'#9ce9de',k<3?5.5:3.5)
 dot(P[7],bad?'#ff7549':'#ffd3a1',bad?7:4)
 if(id==='side'){label(180,18,'侧视省略手臂以显示背架');let y=sy(1120);label(sx(dy),y+4,'300','#f9d1a2')}
 if(id==='front')label(180,18,'指尖下方保留 80 mm')
 get(id).innerHTML=s
 }}
function mode(m){orbit=false;let old=limit,j=+bar.value-old;limit=m;bar.max=m+90;bar.value=j>=0?limit+j:Math.min(+bar.value,m);get('long').setAttribute('aria-pressed',m==60);get('short').setAttribute('aria-pressed',m==32);render()}
bar.oninput=()=>{orbit=false;render()}
rot.oninput=()=>{orbit=true;render()}
get('park').onclick=()=>{orbit=true;raised=false;render()}
get('up').onclick=()=>{orbit=true;raised=true;render()}
get('short').onclick=()=>mode(32);get('long').onclick=()=>mode(60)
for(const [id,k] of [['start',0],['mid',31],['end',90]])get(id).onclick=()=>{orbit=false;bar.value=k===0?0:limit+k;render()}
render()
</script></html>"""
(here/'背挂工位_回程校核.html').write_text(page.replace('__DATA__',data),encoding='utf8')

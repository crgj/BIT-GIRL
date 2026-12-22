'use strict';
const $=id=>document.getElementById(id);
const NS='http://www.w3.org/2000/svg';
const wire='原圖/白模網格.png',colour='原圖/彩色生成圖.png';
function detail(url,box,label){
  const svg=document.createElementNS(NS,'svg'),im=document.createElementNS(NS,'image');
  svg.setAttribute('viewBox',box.join(' '));
  svg.setAttribute('role','img');svg.setAttribute('aria-label',label);
  svg.setAttribute('preserveAspectRatio','xMidYMid slice');
  im.setAttribute('href',url);im.setAttribute('width',1536);im.setAttribute('height',1024);
  svg.append(im);return svg;
}
function activate(parent,chosen) {
  for(const b of $(parent).children)b.setAttribute('aria-pressed',b===chosen);
}
const {wire:outlines,base,chin,span}=BL01,topY=outlines[0].top;
$('head').textContent=(chin-topY)+' px';
$('torso').textContent=(base-topY)+' px  /  '+span+' 頭高';
$('baseline').textContent='正面線稿的縱座標由左上起算，顱頂 '+topY+' px、下頜 '+chin+' px、骨盆底 '+base+' px、最低指尖 '+outlines[0].bottom+' px。';
const focusAreas=[[],
  [['閉眼面甲',[181,27,232,232]],['胸前聚束',[154,302,290,290]]],
  [['枕架與耳軸',[620,18,265,265]],['肩部外框',[644,293,191,191]]],
  [['後頸管路',[1115,27,258,258]],['脊柱分節',[1096,300,298,298]]]
];
function showFocus(i){
  for(const [id,url,tag] of [['lineFocus',wire,'網格'],['colorFocus',colour,'彩圖']]){
    const container=$(id);container.replaceChildren();
    for(const [name,rect] of focusAreas[i]){
      const fig=document.createElement('figure'),caption=document.createElement('figcaption');
      caption.textContent=name+'　/　'+tag;
      fig.append(detail(url,rect,name+' '+tag),caption);
      container.append(fig);
    }
  }
}
const views=[
  [$('viewTitle').textContent,$('viewBody').textContent],
  ['胸前聚束，腰腹交錯','胸前肌束由兩側匯至胸骨中點。腹側長束越過中線，在骨盆底收攏。保留肋間的深色空隙。'],
  ['側面朝右，枕架外露','面甲在耳軸前方轉折，下頜與頸柱分離。枕架後弧接向頸根，圓形肩軸位在胸廓前緣後方。'],
  ['中線露脊，兩側對稱','分節脊柱從後頸延伸到骨盆，肩胛斜束止於脊柱兩旁。兩側藍管向肩端分流。']
];
function changeView(i){
  const [x,right]=BL01.views[i],w=right-x;
  const [title,body]=views[i];
  $('pair').style.setProperty('--aspect',w/1024);
  for(const s of document.querySelectorAll('svg.art'))s.setAttribute('viewBox',x+' 0 '+w+' 1024');
  $('viewTitle').textContent=title;$('viewBody').textContent=body;
  activate('views',$('views').children[i]);
  $('frame').classList.toggle('single',i!==0);
  showFocus(i);
  const guides=$('ruler');
  guides.replaceChildren();
  for(const [name,y] of [['頂',topY],['頜',chin],['盆',base]]){
    const line=document.createElementNS(NS,'line');
    for(const [k,v] of Object.entries({x1:x,x2:x+w,y1:y,y2:y}))line.setAttribute(k,v);
    const tag=document.createElementNS(NS,'text');
    tag.textContent=name+' '+y;
    tag.setAttribute('x',x+6);tag.setAttribute('y',y===topY?y+24:y-8);
    guides.append(line,tag);
  }
}
function split(n){
  $('split').value=n;
  $('pair').style.setProperty('--split',n+'%');
  $('rule').hidden=n===0||n===100;
  $('split').setAttribute('aria-valuetext','線稿 '+n+'%，彩圖 '+(100-n)+'%');
  activate('mode',$('mode').children[n===100?0:n===0?2:1]);
  $('hint').textContent=(n===0||n===100)?'拖動圖面可對照':'左右拖動分界線';
}
$('split').oninput=e=>split(+e.currentTarget.value);
Array.from($('mode').children,b=>b.onclick=()=>split(+b.dataset.pos));
Array.from($('views').children,(b,i)=>b.onclick=()=>changeView(i));
$('guides').onclick=()=>{
  const flag=$('guides').getAttribute('aria-pressed')!=='true';
  $('guides').setAttribute('aria-pressed',flag);
  $('ruler').toggleAttribute('hidden',!flag);
};
changeView(0);split(50);
const parts=[
 ['面甲與枕架','側面',[591,6,336,280],'閉合眼瞼與唇縫保持細薄。耳軸前有一條轉向下頜的弧縫，後方露出雙層顱弓與轉軸。','面甲保留柔和的陶瓷反光。枕架內側留出深色空隙，藍管沿弧線穿過淺色扣件。'],
 ['胸骨與肌束','正面',[119,292,360,300],'兩側鎖骨架在中線下折。胸前寬束以胸骨固定點為中心展開，各束之間露出內層肋條。','把白模的寬帶分成有方向的乳白細絲，邊緣可有少量散絲。固定點和肋間空隙仍需清楚。'],
 ['頸背與脊柱','背面',[1035,148,420,350],'頸柱向下延伸成分節脊柱。左右肩胛各自交叉向內收，止於中央骨架兩側。','以深色脊節分隔兩邊的淺色纖維。頸部的藍色管路繞向雙肩，保持脊柱中線清晰。'],
 ['肩肘與管路','側面',[551,308,372,310],'肩殼外側由圓弧收向下端尖角。雙束從肩下往肘部延伸，管箍橫跨管路。','肩殼與透明框分層，露出細密的碳纖維紋。藍色集中在管腔內，保留箍件遮擋。'],
 ['骨盆與收束','正面',[107,574,384,320],'長束沿腰側下行，交錯後收在底緣中央。左右兩枚髖殼內嵌，底部是一道連續圓弧。','深色編織髖殼與淺色扣板分開。保留收束處的緊固點和底圈輪廓，機身不外露金屬。'],
 ['腕部與手指','側面',[581,755,324,270],'腕部保留兩道橫箍。五指自然垂落，拇指離開掌側，逐節辨認指根、指節與指尖。','腕箍與指節環呈半透明乳白色，掌背和指段保持深色。前臂管路在腕端收束。']
];
function selectDetail(i){
  activate('tabs',$('tabs').children[i]);
  Array.from($('study').querySelectorAll('article'),(node,j)=>node.hidden=i!==j);
}
parts.forEach(([name,view,box,form,finish],i)=>{
  const b=document.createElement('button'),row=document.createElement('article');
  b.textContent=name;b.onclick=()=>selectDetail(i);$('tabs').append(b);
  row.innerHTML='<figure><figcaption>網格線稿</figcaption></figure><figure><figcaption>彩色生成圖</figcaption></figure><div class="copy"><small>0'+(i+1)+'　／　'+view+'</small><h3>'+name+'</h3><p>'+form+'</p><p>'+finish+'</p></div>';
  row.children[0].prepend(detail(wire,box,name+'線稿'));
  row.children[1].prepend(detail(colour,box,name+'彩圖'));
  $('study').append(row);
});
selectDetail(0);
const mid=document.createElement('div');
mid.className='title print-only second';
mid.innerHTML='<h2>構造對照<span>　手臂與骨盆</span></h2><span class="en">01　/　STRUCTURE</span>';
$('study').children[3].before(mid);
const crops=[[185,40,232,145],[181,395,232,145],[625,711,232,145],[640,197,232,145],[616,310,232,145]];
BL01.swatches.forEach(({name,part,hex,rect},i)=>{
  const fig=document.createElement('figure');
  const svg=detail(colour,crops[i],part+'取樣範圍');
  const target=document.createElementNS(NS,'rect');
  ['x','y','width','height'].forEach((key,j)=>target.setAttribute(key,rect[j]));
  svg.append(target);
  fig.innerHTML='<div style="background:'+hex+'"></div><h3>'+name+'</h3><figcaption>'+part+'<code>'+hex+'</code></figcaption>';
  fig.prepend(svg);
  $('samples').append(fig);
});
$('temple').append(detail(colour,[740,79,118,118],'機號位於面甲顳側'));
$('shoulder').append(detail(colour,[661,308,144,144],'機號位於深色肩殼'));
$('print').onclick=()=>window.print();

"use strict";
const id=s=>document.getElementById(s);
const all=s=>[...document.querySelectorAll(s)];
function select(selector,item){for(const b of all(selector))b.setAttribute('aria-pressed',String(item===b))}
const video=document.querySelector('video');
for(const b of all('[data-screen]'))b.onclick=()=>{
  const name=b.dataset.screen;
  const previous=!id(name).hidden;
  select('[data-screen]',b);
  for(const section of all('main section'))section.hidden=section.id!==name;
  if(name!=='link')video.pause();
  else if(!previous && !matchMedia('(prefers-reduced-motion: reduce)').matches)video.play().catch(()=>{});
  typeset();
};
id('replay').onclick=()=>{video.currentTime=0;video.play().catch(()=>{})};
const presets=[
 ['DIJING TECH','帝京理工','DIT'],
 ['ELECTRO OPTICS','光電實驗室','L07'],
 ['HEAVY INDUSTRIES','帝京重工','DHI'],
 ['CORE ASSEMBLY','核心組裝廠','H04'],
 ['OPTOELECTRONICS','光電學院','SOE'],
 ['OPTICAL LINK','光纖介面','B02']];
const fitCanvas=document.createElement('canvas').getContext('2d');
function typeset(){
  const text=id('input').value, size=Number(id('size').value), space=Number(id('spacing').value)/100;
  const title=id('spec');
  title.textContent=text;
  fitCanvas.font='100px Relay, sans-serif';
  let ratio=fitCanvas.measureText(text).width/100+[...text].length*space;
  const z=Math.min(size,Math.max(1,id('stage').clientWidth*.87/Math.max(.1,ratio)));
  title.style.fontSize=z+'px';
  title.style.letterSpacing=space+'em';
  id('scale').textContent=size+' px';
  id('gap').textContent=space.toFixed(4)+' em';
}
for(const b of all('[data-preset]'))b.onclick=()=>{
  select('[data-preset]',b);
  const [t,sub,code]=presets[Number(b.dataset.preset)];
  const size=74,space=3.51;
  id('stage').classList.add('fixed');
  id('presetlayer').src='玻璃字標/'+code+'-全幅定位.svg';
  id('presetlayer').alt=[t,sub,code].join(' ');
  id('input').value=t;id('sub').textContent=sub;id('code').textContent=code;
  id('size').value=size;id('spacing').value=space;
  typeset();
};
id('input').oninput=id('size').oninput=id('spacing').oninput=()=>{
  select('[data-preset]',null);
  id('stage').classList.remove('fixed');typeset()
};
window.addEventListener('resize',typeset);
document.fonts.ready.then(typeset);
typeset();
let background=0;
id('bg').onclick=()=>{
  background=(background+1)%3;
  id('stage').classList.toggle('white',background===1);
  id('stage').classList.toggle('black',background===2);
  id('bg').textContent='背景　/　'+['冷光玻璃','霧白','墨黑'][background];
};
let unit=0, mark=false, invert=false;
function showUnit(){
  const code=['DIT','SOE','L07','DHI'][unit];
  const path='單位識別/'+code+'-'+(mark?'校標':'中英組合')+'-'+(invert?'反白':'墨色')+'.svg';
  id('lockup').src=path;
  id('lockup').alt=code+(mark?'獨立標記':'組合標誌');
  id('download').href=path;
  id('invert').setAttribute('aria-pressed',String(invert));
  id('symbol').setAttribute('aria-pressed',String(mark));
  document.querySelector('.plate').className='plate'+(invert?' dark':'')+(mark?' mark':'');
}
for(const b of all('[data-unit]'))b.onclick=()=>{
  unit=Number(b.dataset.unit);
  select('[data-unit]',b);showUnit();
};
id('invert').onclick=()=>{invert=!invert;showUnit()};
id('symbol').onclick=()=>{mark=!mark;showUnit()};

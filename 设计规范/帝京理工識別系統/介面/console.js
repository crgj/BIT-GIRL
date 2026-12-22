"use strict";
const $ = id => document.getElementById(id);
const configs = {
  lab:{unit:"帝京實驗室",location:"B2 · L07 / MATERIALS LAB",test:"磁軸承校準",english:"BEARING CALIBRATION",
       sample:"DJ-07-042",label:"開始校準",axis:"AXIS  XY",initial:0.08,temp:22.4,metric:"軸心偏移",code:"OFFSET"},
  heavy:{unit:"帝京重工",location:"B3 · H04 / CORE ASSEMBLY",test:"組裝間隙檢測",english:"ASSEMBLY INSPECTION",
       sample:"DJ-04-016",label:"開始檢測",axis:"AXIS  Z",initial:0.17,temp:26.8,metric:"裝配間隙",code:"GAP"}
};
let config=configs.lab;
let phase="idle", timer=null, progress=0, fault=false;
const historyList=[];
function setMessage(text,warning=false){
  $("status").textContent=text;
  $("status").classList.toggle("warning",warning);
}
function updateNumbers(){
  const ratio=progress/100;
  const end=fault?0.36:0.01;
  $("offset").textContent=(config.initial*(1-ratio)+end*ratio).toFixed(2)+" mm";
  $("temperature").textContent=(config.temp+ratio*1.2).toFixed(1)+" °C";
  $("percent").textContent=String(progress).padStart(2,"0")+"%";
  document.querySelector("progress").value=progress;
}
function record(label){
  if(!$("logging").checked)return;
  if(!historyList.length)$("records").replaceChildren();
  const item=document.createElement("li");
  item.textContent=[config.unit,config.sample,label,$("offset").textContent,$("percent").textContent].join("　/　");
  historyList.push(item);
  $("records").prepend(item);
  $("count").textContent=String(historyList.length).padStart(2,"0");
}
function setPhase(next){
  phase=next;
  const running=next==="running",busy=running||next==="paused";
  clearInterval(timer);
  document.body.classList.toggle("running",running);
  $("stage").textContent={idle:"待命",running:"處理中",paused:"已暫停",done:"完成",review:"待確認",aborted:"已中止"}[next];
  $("start").firstElementChild.textContent=running?"暫停":busy?"繼續":config.label;
  $("start").lastElementChild.src="圖示/"+(running?"pause":busy?"play":"right")+".svg";
  $("stop").disabled=!busy;
  $("fault").disabled=$("logging").disabled=$("reset").disabled=busy;
  document.querySelectorAll("nav button").forEach(b=>{b.disabled=busy});
  if(running)timer=setInterval(tick,100);
  updateNumbers();
}
function tick(){
  progress=Math.min(100,progress+2);
  if(progress<100){updateNumbers();return}
  setPhase(fault?"review":"done");
  record($("stage").textContent);
  setMessage(fault?"偏差模擬已觸發。取消「模擬偏差」後可重新測試。":config.test+"完成，模擬結果通過。",fault);
}
function reset(){
  fault=false;
  $("fault").checked=false;
  $("logging").checked=true;
  progress=0;
  setPhase("idle");
  setMessage("待命。請"+config.label+"。");
}
$("start").onclick=()=>{
  if(phase==="running"){setPhase("paused");setMessage("已暫停，可繼續或中止。");return}
  if(phase!=="paused"){
    progress=0;
    fault=$("fault").checked;
  }
  setPhase("running");
  setMessage(config.test+"中，請稍候。");
};
$("stop").onclick=()=>{
  setPhase("aborted");
  record("中止");
  setMessage("測試已中止。可重設參數或重新開始。",true);
};
$("reset").onclick=reset;
$("log").onclick=()=>{
  const show=$("records").hidden;
  $("records").hidden=!show;
  $("log").setAttribute("aria-expanded",String(show));
};
function openPage(button){
  const tab=button.dataset.page;
  document.querySelectorAll("nav button").forEach(b=>b.setAttribute("aria-pressed",String(button===b)));
  document.body.className=tab;
  $("station").hidden=tab==="type";
  $("type").hidden=tab!=="type";
  if(tab==="type")return;
  config=configs[tab];
  $("emblem").src="../標誌/"+config.unit+"-徽記-反白.svg";
  $("name").textContent=config.unit;
  for(const id of ["location","sample","test","english","axis"])$(id).textContent=config[id];
  const code=document.createElement("small");
  code.textContent=config.code;
  $("measure").replaceChildren(config.metric+" ",code);
  reset();
}
document.querySelectorAll("nav button").forEach(b=>b.onclick=()=>openPage(b));
function typeset(){
  $("sampleText").textContent=$("copy").value;
  $("number").textContent=$("size").value+" px";
  $("sampleText").style.fontSize=$("size").value+"px";
}
$("copy").oninput=$("size").oninput=typeset;
$("reverse").onclick=()=>$("specimen").classList.toggle("reverse");
document.querySelectorAll(".presets button").forEach(b=>b.onclick=()=>{
  $("copy").value=b.textContent;typeset();
});
$("size").value=Math.min(96,Math.floor(innerWidth*.17));
typeset();
reset();

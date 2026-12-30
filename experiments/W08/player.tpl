<!doctype html><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>ZM-01 · W08 | Landing lab</title>
<style>
*{box-sizing:border-box}body{margin:0;background:#f7f5ef;color:#11323a;font:16px/1.55 system-ui,sans-serif}main{max-width:1060px;margin:4vw auto;padding:0 4vw}header,.controls,.row{display:flex;align-items:center;gap:18px;flex-wrap:wrap}header{justify-content:space-between;letter-spacing:.08em;font-weight:700}h1{font-size:clamp(26px,4.3vw,52px);line-height:1.2;letter-spacing:-.04em;margin:32px 0 8px}p{max-width:800px}button{cursor:pointer;padding:9px 14px;font:inherit;border:1px solid #98b2b2;background:none;color:inherit;border-radius:8px}button:hover{background:#c2e0db}#play{background:#11323a;color:white;min-width:85px}svg{width:100%;display:block;background:white;border-radius:14px;margin-top:22px}input{width:100%;accent-color:#008576;margin:20px 0}.row{justify-content:space-between;font-variant-numeric:tabular-nums;font-weight:650}.foot{font-size:14px;color:#47616a;border-top:1px solid #c8d1cd;padding-top:16px;margin-top:24px}.controls{gap:9px}text{font:17px system-ui,sans-serif;fill:#33545d}#clock{margin-left:auto;font-variant-numeric:tabular-nums}a{color:#065c55}
</style>
<main><header><span>ZM-01　 /　 W08　 ·　 MUJOCO</span><button id="lang">English</button></header>
<h1 id="title"></h1><p id="sub"></p>
<div class="row"><span id="counter"></span><span id="phase"></span><span id="left" style="color:#007465"></span><span id="right" style="color:#b14a13"></span></div>
<svg viewBox="0 0 940 400" role="img" aria-label="Sole centre sections in two lanes with load histories">
<path d="M50 120H890 M50 240H890 M50 355H890" fill="none" stroke="#9bb7b5" stroke-width="2"/>
<path d="M400 120v-4h17.5v4 M400 240v-4h17.5v4" fill="#21383b" stroke="#21383b"/>
<path d="M409 45V250" stroke="#52696e" stroke-dasharray="4 5"/><text x="409" y="30" text-anchor="middle">135 mm</text>
<text x="20" y="100">L</text><text x="20" y="220">R</text>
<polygon id="shoeL" fill="#008576"/><polygon id="shoeR" fill="#dd6d32"/>
<g fill="none" stroke-width="2"><polyline id="curveL" stroke="#008576"/><polyline id="curveR" stroke="#dd6d32"/></g>
<path id="cursor" stroke="#17333b" stroke-width="2"/>
<text x="50" y="381">0 s</text><text x="890" y="381" text-anchor="end" id="end"></text></svg>
<input type="range" step="1" min="0" value="0" id="seek" aria-label="Time">
<div class="controls"><button id="play"></button><button id="back">− 0.1 s</button><button id="next">+ 0.1 s</button><button id="focus"></button><span id="clock"></span></div>
<p class="foot" id="note"></p></main>
<script>
const frames=DATA_HERE;
const $=x=>document.getElementById(x),Z=frames.length-1,seek=$('seek'),T=frames[Z][0];
let en=false,playing=false,ms=0,last=0;
const lang=(a,b)=>en?b:a, at=n=>50+840*n/T;
seek.max=Z;$('end').textContent=(T/1000).toFixed(2)+' s';
for(let j=0;j<2;j++)$('curve'+'LR'[j]).setAttribute('points',frames.map(r=>at(r[0]).toFixed(1)+','+(355-r[3+j]*2.15).toFixed(1)).join(' '));
function draw(){
const k=Math.max(0,Math.min(Z,Math.round((ms-20)/20))),r=frames[k];seek.value=k;
$('counter').textContent=lang('落脚 ','Steps ')+r[1]+' / 10';
$('phase').textContent=en?r[2]:({Stand:'站立',Center:'回中',Settle:'落稳',Shift:'移重',Swing:'摆腿'})[r[2]];
$('clock').textContent=(r[0]/1000).toFixed(2)+' s';
$('play').textContent=playing?lang('暂停','Pause'):lang('播放','Play');
for(let j=0;j<2;j++){
$(j?'right':'left').textContent=(j?lang('右脚 ','Right '):lang('左脚 ','Left '))+r[3+j].toFixed(2)+' N';
let v=[];for(let b=5+8*j;b<13+8*j;b+=2)v.push((50+1.75*(70+r[b]))+','+(120+120*j-4*r[b+1]));
$('shoe'+'LR'[j]).setAttribute('points',v.join(' '))}
$('cursor').setAttribute('d','M'+at(r[0])+' 264v94')}
function labels(){
$('lang').textContent=lang('English','中文');$('title').textContent=lang('脚落地以后，能站稳吗？','What happens after touchdown?');
$('sub').textContent=lang('两只脚沿同一条路线前进。图中分行显示左右脚，虚线是距起点 135 mm 的凸条。下方两条曲线是足底载荷。','Both feet cross the same 1 mm ridge. Each lane shows one sole. The traces below show left and right foot loads.');
$('note').textContent=lang('MuJoCo 仿真 · 每 20 ms 取样，垂直方向放大约 2.29 倍。画面是足底中线截面。步数在摆腿结束时更新，整轮还须两脚承重、停稳并检查触限。','MuJoCo simulation · Sampled every 20 ms. Vertical scale is 2.29× horizontal. Each shape is the sole center section. The step counter updates before settling. Final checks also require supported stops and no drive saturation.');
$('focus').textContent=lang('看第 7 步','Inspect step 7');draw()}
function jump(t){playing=false;ms=Math.min(T,Math.max(20,t));draw()}
$('play').onclick=()=>{if(ms>=T)ms=20;playing=!playing;last=performance.now();draw()};
$('back').onclick=()=>jump(ms-100);$('next').onclick=()=>jump(ms+100);$('focus').onclick=()=>jump(frames.find(r=>r[1]==7)[0]-300);
seek.oninput=()=>jump(frames[+seek.value][0]);$('lang').onclick=()=>{en=!en;labels()};
function tick(t){if(playing){ms=Math.min(T,ms+t-last);last=t;if(ms>=T)playing=false;draw()}requestAnimationFrame(tick)}
ms=frames.find(r=>r[1]===3&&r[2]==='Swing')[0]+400;labels();requestAnimationFrame(tick);
</script>

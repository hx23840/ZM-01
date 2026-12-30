<!doctype html><html lang="zh"><meta charset=utf-8><meta name="viewport" content="width=device-width, initial-scale=1"><title>ZM-01 · W09 | Walking trials</title>
<style>
*{box-sizing:border-box}body{font:16px/1.55 system-ui,-apple-system,sans-serif;background:#f7f6f1;color:#15383e;margin:0}
main{width:min(94%,1040px);margin:auto;padding:26px 8px}header,.row,nav{display:flex;gap:12px;align-items:center;flex-wrap:wrap}header{justify-content:space-between;letter-spacing:.07em;font-weight:720}h1{font-size:clamp(25px,4vw,38px);letter-spacing:-.03em;line-height:1.17;margin:18px 0}select,button{font:inherit;border:1px solid #9cb3b2;background:transparent;border-radius:8px;padding:7px 12px;color:inherit;cursor:pointer;max-width:100%}select{background:white}button:hover{background:#d9edeb}#play{background:#13383e;color:white;min-width:84px}#summary{font-weight:600;margin:0 0 0 auto}#stats{display:grid;grid-template-columns:repeat(5,1fr);margin:18px 0 12px;gap:10px;font-size:14px;color:#4c6668}b{font-size:clamp(19px,2.4vw,25px);color:#13383e;display:block;font-variant-numeric:tabular-nums}section{background:white;border:1px solid #dce4df;border-radius:14px;padding:10px 16px}svg,input{width:100%;display:block}text{font:17px system-ui,sans-serif;fill:#29484c}input{accent-color:#00806a;margin:9px 0 14px}nav{gap:8px}nav button,nav select{font-size:15px}#clock{margin-left:auto;font-variant-numeric:tabular-nums}p{font-size:14px;color:#465d60;max-width:970px}#why{font-size:16px;color:#15383e} @media(max-width:680px){main{padding:15px 1px}section{padding:8px 5px}#stats{grid-template-columns:repeat(3,1fr)}#summary{margin:0}#clock{margin:0}nav{gap:6px}text{font-size:20px}}
</style><main><header><span>ZM-01　 /　 W09　 ·　 MUJOCO</span><button id="lang"></button></header><h1 id="title"></h1><div class="row"><select id="case" aria-label="Trial"></select><span id="summary"></span></div><div id="stats"></div>
<section><svg id="scope" viewBox="0 0 960 365" role="img" aria-label="Foot position, gait mode, body inclination and vertical loads"></svg><input id="seek" type="range" min="0" step="1" aria-label="Time">
<nav><button id="play"></button><button id="event"></button><button id="prev">− 0.1 s</button><button id="next">+ 0.1 s</button><select id="speed" aria-label="Speed"><option>0.25×</option><option selected>1×</option><option>2×</option><option>4×</option></select><span id="clock"></span></nav></section>
<p id="why"></p><p id="note"></p></main>
<script>
const records=@@DATA@@, $=id=>document.getElementById(id), svg=$('scope'),seek=$('seek');
let en=false,id=0,ms=0,run=false,last=0,D,end,markers,px,time,modeEvents;
const L=(z,e)=>en?e:z,green='#007a68',orange='#cd5927',blue='#385eb2',red='#ad3833';
const labels=[['连续 4 条凸条','Four ridges'],['两次进出短步态','Two separated ridges'],['越障中向左推 1 N','1 N leftward push on ridge'],['摆腿时向左推 3 N','3 N leftward push in swing'],['摆腿时向后推 3 N','3 N backward push in swing'],['单条 · 135 mm','Single ridge · 135 mm'],['平地 · 50 + 6 步','Level · 50 + 6 steps']];
const rect=(x,y,w,h,c)=>'<rect x="'+x+'" y="'+y+'" width="'+w+'" height="'+h+'" fill="'+c+'"/>',text=(x,y,s,c='#29484c')=>'<text x="'+x+'" y="'+y+'" style="fill:'+c+'">'+s+'</text>';
function init(reset){
const [name,centers,events,force,recovery,limit,pass,rows]=records[id];D=rows;end=D.at(-1)[1];seek.max=D.length-1;modeEvents=events;
px=x=>112+817*(x+.065)/(.15+Math.max(...D.map(a=>Math.max(a[9],a[10]))));time=t=>112+817*t/end;
markers=[...(force?[force-100,force+80+(recovery||0)]:[]),...events.map(e=>e.ms)].sort((a,b)=>a-b);
if(reset){ms=force?force+40:(markers[0]||2500)+40;run=false}
$('lang').textContent=L('English','中文');$('title').textContent=L('从接地到恢复平衡','From touchdown to balance');
$('case').innerHTML=labels.map((x,i)=>'<option value="'+i+'">'+L(...x)+'</option>').join('');$('case').value=id;
$('summary').textContent=(pass?L('通过','Pass'):L('未通过','Fail'))+'　'+L('触限 ','Saturation ')+limit+' ms';$('summary').style.color=pass?green:red;
$('event').textContent=L('下一事件','Next event');$('event').disabled=!markers.length;
let s=text(12,38,L('左脚','Left'),green)+text(12,70,L('右脚','Right'),orange)+rect(112,22,817,18,'#ecf0ef')+rect(112,54,817,18,'#ecf0ef');
for(let x of centers)s+=rect(px(x/1000-.005),12,px(.01)-px(0),74,'#49595e');
s+='<circle id="lf" cy="31" r="10" fill="'+green+'"/><circle id="rf" cy="63" r="10" fill="'+orange+'"/>';
s+=text(12,124,L('步态','Gait'))+rect(112,105,817,23,green);
for(let i=0;i<events.length;i++){if(events[i].to=='short')s+=rect(time(events[i].ms),105,time(events[i+1]?.ms??end)-time(events[i].ms),23,orange)}
s+=text(12,181,L('倾角','Tilt'),blue)+text(12,205,'0–'+Math.max(6,Math.ceil(Math.max(...D.map(a=>a[4]))))+'°')+text(12,274,L('足底力','Loads'))+text(12,298,'0–40 N');
for(let y of [148,226,246,324])s+=rect(112,y,817,1,'#d2dfdd');
for(let [i,c,y,scale] of [[4,blue,226,78/Math.max(6,Math.ceil(Math.max(...D.map(a=>a[4]))))],[5,green,324,78/40],[6,orange,324,78/40]])s+='<polyline fill="none" stroke="'+c+'" stroke-width="1.9" points="'+D.map(r=>time(r[1]).toFixed(1)+','+(y-scale*r[i]).toFixed(1)).join(' ')+'"/>';
if(force){s+=rect(time(force),97,Math.max(3,time(80)-112),227,red);if(recovery)s+=rect(time(force+80+recovery),97,2,227,'#654495')}
s+=text(112,352,'0 s')+text(847,352,(end/1000).toFixed(2)+' s')+'<path id="cursor" stroke="#092f37" stroke-width="2" stroke-dasharray="4 3"/>';svg.innerHTML=s;
$('why').textContent=force?L('红线表示 80 ms 推力，紫线表示达到恢复判据。撤力后用时 ','Red marks the 80 ms push. Purple marks the recovery gate. Time after release ')+(recovery??'—')+' ms. '+(limit?L('虽然站稳，驱动触限导致本轮失败。','The robot settled but exceeded the drive criterion.'):''):L('绿色为常步，橙色为短步。足底提前接地或角速度偏高时，在下一次双脚站稳后切换。连续 3 步平稳才切回。','Green shows normal steps and orange shows short steps. Early contact or elevated angular speed triggers a change after settling. Three quiet steps restore normal walking.');
$('note').textContent=L('顶部两点是左右脚底中心沿前进方向的位置，深灰色为凸条。下面的时间轴显示步态、机身倾角和左右足底力。回放每 20 ms 采样，原始判定每 5 ms 更新。','Top dots track sole centers along the travel axis. Gray bands mark ridges. The timeline shows gait, tilt and left/right foot loads. Samples are 20 ms apart. The controller updates every 5 ms.');
draw()}
function draw(){let i=Math.min(D.length-1,Math.max(0,Math.round(ms/20)-1)),a=D[i];seek.value=i;$('lf').setAttribute('cx',px(a[9]));$('rf').setAttribute('cx',px(a[10]));$('cursor').setAttribute('d','M'+time(a[1])+' 97v227');
$('stats').innerHTML=[[L('已落脚步数','Step count'),a[2]+' / '+D.at(-1)[2]],[L('步态','Gait'),a[3]?L('短步','Short'):L('常步','Normal')],[L('倾角','Tilt'),a[4].toFixed(2)+'°'],[L('左脚','Left'),a[5].toFixed(1)+' N'],[L('右脚','Right'),a[6].toFixed(1)+' N']].map(([k,v])=>'<div>'+k+'<b>'+v+'</b></div>').join('');
$('clock').textContent=(a[1]/1000).toFixed(2)+' s';$('play').textContent=run?L('暂停','Pause'):L('播放','Play')}
function jump(t){ms=Math.max(20,Math.min(end,t));run=false;draw()}
$('lang').onclick=()=>{en=!en;init(false)};$('case').onchange=e=>{id=+e.target.value;init(true)};
$('event').onclick=()=>jump((markers.find(t=>t>ms+20)??markers[0])+20);
seek.oninput=()=>jump(D[+seek.value][1]);$('next').onclick=()=>jump(ms+100);$('prev').onclick=()=>jump(ms-100);
$('play').onclick=()=>{if(ms>=end)ms=20;run=!run;last=performance.now();draw()};
function animate(t){if(run){ms=Math.min(end,ms+(t-last)*parseFloat($('speed').value));last=t;if(ms>=end)run=false;draw()}requestAnimationFrame(animate)}
init(true);requestAnimationFrame(animate);
</script></html>

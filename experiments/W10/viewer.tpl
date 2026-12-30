<!doctype html><html lang="zh-CN"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>ZM-01 / W10 · Walking trials</title>
<style>
*{box-sizing:border-box}body{margin:0;background:#f5f3ec;color:#173532;font:15px/1.6 system-ui,sans-serif}main{max-width:940px;margin:auto;padding:24px 18px}header,.flex{display:flex;align-items:center;justify-content:space-between;gap:10px;flex-wrap:wrap}
header{border-bottom:1px solid #abc1ba;padding-bottom:14px;font:700 14px monospace;letter-spacing:1px}b{color:#af481a}h1{margin:22px 0 7px;font-size:clamp(24px,5vw,36px)}select,button{border:1px solid #a8bab6;max-width:100%;background:white;border-radius:7px;padding:9px;font:inherit;color:#143732}button{cursor:pointer}select{flex:1;min-width:140px}section{background:#fff;border-radius:14px;padding:18px;margin:16px 0}input{accent-color:#1a786e;flex:1;min-width:100px}#cards{display:grid;grid-template-columns:repeat(4,1fr);gap:10px}strong{display:block;font:600 clamp(18px,3vw,27px) system-ui;font-variant-numeric:tabular-nums}small,p{color:#536963}p{margin:6px 0 15px}svg{width:100%;display:block;overflow:visible}text{font:14px system-ui;fill:#536963}#note{font-size:14px}#status{font-weight:700}.fail{color:#b63d19}.ok{color:#087567}#info{font-size:14px;min-height:1.5em}h3{margin:14px 0 0;font-size:15px}
@media(max-width:590px){#cards{grid-template-columns:1fr 1fr}section{padding:12px}main{padding:14px 12px}select{width:100%;flex-basis:100%}text{font-size:20px}#info{font-size:13px}}
</style>
<main><header>ZM-01 <b>W10</b> / MUJOCO <button id="lang">English</button></header>
<h1 id="title"></h1><p id="intro"></p>
<div class="flex"><select id="group" aria-label="Group"></select><select id="pick" aria-label="Trial"></select></div>
<section><div class="flex"><div id="status"></div><small id="policy"></small></div>
<div id="cards"></div><h3 id="label"></h3><svg id="fig" viewBox="0 0 760 274" role="img"></svg>
<div class="flex"><button id="go">▶</button><input type="range" id="scrub" min="1" aria-label="Landing"><output id="step"></output></div>
<div id="info"></div></section><section id="note"></section><p id="foot"></p></main>
<script>
const data=DATA_HERE, $=id=>document.getElementById(id);
let en=false,timer,selected='double',key='lane';
const t=(zh,eng)=>en?eng:zh;
const groups={lane:['直线行走','Straight line'],pulse:['四向受推','Four directions'],timing:['受推时刻','Pulse timing'],surface:['连续坡面','Connected ramps'],holdout:['附加路面','Extra profiles'],combined:['坡面受推','Ramps + pulse'],mixed:['凸条受推','Ridge + pulse'],limit:['极限测试','Stress tests'],ridge:['单凸条','Single ridge'],baseline:['W09 对照','W09 controls'],ablation:['关闭部分反馈','Ablations']};
function opt(v,s){return new Option(s,v)}
function setup(){
 $('lang').textContent=t('English','中文'); document.documentElement.lang=t('zh-CN','en');
 $('title').textContent=t('每一步，偏了多少？','How far did each step drift?');
 $('intro').textContent=t('选一条路线，拖动滑块检查落脚点。双凸条路线叠加了 W09 的同场对照。','Scrub the recorded footfalls. The double-ridge run includes its W09 comparison.');
 $('group').replaceChildren(...Object.entries(groups).map(([k,v])=>opt(k,t(...v))));$('group').value=key;
 $('pick').replaceChildren(...data.filter(d=>d.group===key).map(d=>opt(d.name,(d.pass?'✓ ':'× ')+d.name)));$('pick').value=selected;
 $('label').textContent=t('落脚时两脚中心的中点 · 横向偏移 (mm)','Midpoint of both soles at touchdown · lateral offset (mm)');
 $('foot').textContent=t('仿真记录 · 横轴为落脚次数，按步回放。图中纵向放大，终点数字为停稳后机身位置。','Simulation only · one frame per footfall. Vertical scale exaggerated. End values refer to the base after stopping on completed runs.');
 reset()
}
function current(){return data.find(d=>d.name===selected)}
function stop(){clearInterval(timer);timer=null;$('go').textContent='▶'}
function reset(){stop();let d=current();$('scrub').max=d.pts.length;$('scrub').value=d.pts.length;draw()}
function draw(){
 let d=current(),n=+$('scrub').value,a=d.pts[n-1],ref=selected==='double'?data.find(x=>x.name==='w09_double'):null;
 $('status').className=d.pass?'ok':'fail';$('status').textContent=d.pass?t('通过','Pass'):d.walk_ok?t('完成行走，轨迹超限','Walk complete · tracking failed'):t('步行或恢复未通过','Walk or recovery failed');
 $('policy').textContent=d.policy+'  /  '+d.name;
 let rows=[[t('有效步','Valid steps'),d.valid+' / '+d.bouts.reduce((a,b)=>a+b)],[t('结束横偏','End offset'),d.y_mm.toFixed(2)+' mm'],[t('全程最大偏航','Peak yaw'),d.peak_yaw_deg.toFixed(2)+'°'],[t('最大滑移','Peak slip'),d.slip_mm.toFixed(2)+' mm']];
 $('cards').innerHTML=rows.map(([s,v])=>'<div><small>'+s+'</small><strong>'+v+'</strong></div>').join('');
 let m=Math.ceil(Math.max(10,d.max_mid_mm,ref?.max_mid_mm||0)/5)*5,x=i=>70+i*654/d.pts.length,y=v=>125-102*v/m;
 let g='';
 for(let val of [m,0,-m])g+='<path d="M70 '+y(val)+'H724" stroke="'+(val?'#dee4e1':'#879d95')+'"/><text x="56" text-anchor="end" y="'+(y(val)+6)+'">'+val+'</text>';
 const line=(p,col,w)=>'<polyline stroke="'+col+'" stroke-width="'+w+'" fill="none" points="70,125 '+p.map((r,i)=>x(i+1)+','+y(r[3])).join(' ')+'"/>';
 if(ref)g+=line(ref.pts,'#d76e30',3)+'<text x="80" y="264" style="fill:#a44a1b">W09</text>';
 g+=line(d.pts,'#bcdad5',2)+line(d.pts.slice(0,n),'#087567',4)+'<circle r="7" fill="#087567" cx="'+x(n)+'" cy="'+y(a[3])+'"/><text x="724" y="264" text-anchor="end">'+d.policy+' · '+n+' / '+d.pts.length+'</text>';
 $('fig').innerHTML=g;$('step').textContent=n+' / '+d.pts.length;
 $('info').textContent=(a[0]/1000).toFixed(2)+' s   ·   '+t('横偏 ','Offset ')+a[3].toFixed(2)+' mm   ·   '+t('偏航 ','Yaw ')+a[2].toFixed(2)+'°';
 let note=[t('前进 ','Travel ')+d.x_mm.toFixed(1)+' mm · '+t('结束偏航 ','End yaw ')+d.yaw_deg.toFixed(2)+'°'];
 if(d.centers)note.push(t('凸条中心 ','Ridge centers ')+d.centers.join(' / ')+' mm');
 if(d.profile)note.push(t('坡面节点高度 ','Surface heights ')+d.profile.join(' → ')+' mm · '+t('间距 ','Pitch ')+d.dx+' mm');
 if(d.pulse)note.push(t('水平推力 ','Horizontal force ')+d.pulse[3]+' / '+d.pulse[4]+' N (x / y) · '+d.pulse[5]+' ms · '+t('恢复 ','Recovery ')+(d.recovery_ms?d.recovery_ms+' ms':'—'));
 if(d.lane)note.push(t('验收上限为结束横偏 10 mm、结束偏航 1°、全程偏航 5°、落脚中点横偏 15 mm。','Limits for final offset, final yaw, peak yaw and touchdown midpoint offset are 10 mm, 1°, 5° and 15 mm.'));
 if(d.fault)note.push(d.fault);$('note').innerHTML=note.join('<br>');
}
$('lang').onclick=()=>{en=!en;setup()};$('group').onchange=e=>{key=e.target.value;selected=data.find(d=>d.group===key).name;setup()};$('pick').onchange=e=>{selected=e.target.value;reset()};$('scrub').oninput=()=>{stop();draw()};
$('go').onclick=()=>{if(timer)return stop();let r=$('scrub');if(+r.value===+r.max)r.value=1;draw();$('go').textContent='Ⅱ';timer=setInterval(()=>{r.value=+r.value+1;draw();if(+r.value>=+r.max)stop()},450)};
setup();
</script></html>

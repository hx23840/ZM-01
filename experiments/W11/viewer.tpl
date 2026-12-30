<!doctype html><html lang="zh-CN"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>ZM-01 / W11 · Walking trials</title>
<style>
*{box-sizing:border-box}body{margin:0;background:#f5f3ec;color:#173532;font:15px/1.6 system-ui,sans-serif}main{max-width:940px;margin:auto;padding:24px 18px}header,.flex{display:flex;align-items:center;justify-content:space-between;gap:10px;flex-wrap:wrap}
header{border-bottom:1px solid #abc1ba;padding-bottom:14px;font:700 14px monospace;letter-spacing:1px}b{color:#af481a}h1{margin:22px 0 7px;font-size:clamp(24px,5vw,36px)}select,button{border:1px solid #a8bab6;max-width:100%;background:white;border-radius:7px;padding:9px;font:inherit;color:#143732}button{cursor:pointer}select{flex:1;min-width:140px}section{background:#fff;border-radius:14px;padding:18px;margin:16px 0}input{accent-color:#1a786e;flex:1;min-width:100px}#cards{display:grid;grid-template-columns:repeat(4,1fr);gap:10px}strong{display:block;font:600 clamp(18px,3vw,27px) system-ui;font-variant-numeric:tabular-nums}small,p{color:#536963}p{margin:6px 0 15px}svg{width:100%;display:block;overflow:visible}text{font:14px system-ui;fill:#536963}#note{font-size:14px}#status{font-weight:700}.fail{color:#b63d19}.ok{color:#087567}#info{font-size:14px;min-height:1.5em}h3{margin:14px 0 0;font-size:15px}
@media(max-width:590px){#cards{grid-template-columns:1fr 1fr}section{padding:12px}main{padding:14px 12px}select{width:100%;flex-basis:100%}text{font-size:20px}#info{font-size:13px}}
</style>
<main><header>ZM-01 <b>W11</b> / MUJOCO <button id="lang">English</button></header>
<h1 id="title"></h1><p id="intro"></p>
<div class="flex"><select id="group" aria-label="Group"></select><select id="pick" aria-label="Trial"></select></div>
<section><div class="flex"><div id="status"></div><small id="policy"></small></div>
<div id="cards"></div><h3 id="label"></h3><svg id="fig" viewBox="0 0 760 274" role="img"></svg>
<div class="flex"><button id="go">▶</button><input type="range" id="scrub" min="1" aria-label="Landing"><output id="step"></output></div>
<div id="info"></div></section><section id="note"></section><p id="foot"></p></main>
<script>
const data=DATA_HERE, $=id=>document.getElementById(id);
let en=false,timer,selected='holdout_2',key='holdout';
const t=(zh,eng)=>en?eng:zh;
const groups={cap:['缩腿上限对照','Relief controls'],slow:['关闭加速落脚','Catch disabled'],stress:['5 N 联合偏差','5 N with errors'],aligned:['平地标定后复测','After alignment'],lane:['直线行走','Straight line'],pulse:['四向受推','Four directions'],timing:['受推时刻','Pulse timing'],surface:['连续坡面','Connected ramps'],holdout:['附加路面','Extra profiles'],combined:['坡面受推','Ramps + pulse'],mixed:['凸条受推','Ridge + pulse'],limit:['极限测试','Stress tests'],ridge:['单凸条','Single ridge'],reference:['W10 对照','W10 controls'],sensor:['传感器误差','Sensor errors'],motor:['舵机差异','Drive variation'],joint:['联合偏差','Combined errors'],recorded:['VN-100 实测回放','VN-100 noise replay'],extra:['5 N 扩展测试','Extra 5 N trials'],boundary:['5 N 不同时刻','5 N timing sweep'],terrain_noise:['坡面与联合偏差','Ramps with errors'],raw:['未标定','Untrimmed'],trim:['静态标定','Trimmed']};
function opt(v,s){return new Option(s,v)}
function setup(){
 $('lang').textContent=t('English','中文'); document.documentElement.lang=t('zh-CN','en');
 $('title').textContent=t('每一步，偏了多少？','How far did each step drift?');
 $('intro').textContent=t('选一条路线，拖动滑块检查落脚点。两条复测坡面可与 W10 对照。橙线表示 W10，绿线表示 W11。','Scrub the recorded footfalls. Orange shows W10 where available. Green shows the selected run.');
 $('group').replaceChildren(...Object.entries(groups).map(([k,v])=>opt(k,t(...v))));$('group').value=key;
 $('pick').replaceChildren(...data.filter(d=>d.group===key).map(d=>opt(d.name,(d.pass?'✓ ':'× ')+d.name)));$('pick').value=selected;
 $('label').textContent=t('落脚时两脚中心的中点 · 横向偏移 (mm)','Midpoint of both soles at touchdown · lateral offset (mm)');
 $('foot').textContent=t('仿真记录 · 横轴为落脚次数，按步回放。图中纵向放大，终点数字为停稳后机身位置。','Simulation only · one frame per footfall. Vertical scale exaggerated. End values refer to the base after stopping on completed runs.');
 reset()
}
function current(){return data.find(d=>d.name===selected)}
function stop(){clearInterval(timer);timer=null;$('go').textContent='▶'}
function reset(){stop();let d=current();$('go').disabled=$('scrub').disabled=!d.pts.length;$('scrub').max=d.pts.length;$('scrub').value=d.pts.length;draw()}
function draw(){
 let d=current();if(!d.pts.length){$("status").textContent=t("未完成落脚","No landings");$("fig").innerHTML="";$("cards").textContent="";$("note").textContent=d.fault;return} let n=+$('scrub').value,a=d.pts[n-1],ref=data.find(x=>x.name==='w10_'+selected);
 $('status').className=d.pass?'ok':'fail';$('status').textContent=d.pass?t('通过','Pass'):d.walk_ok?t('完成行走，轨迹超限','Walk complete · tracking failed'):t('步行或恢复未通过','Walk or recovery failed');
 $('policy').textContent=d.policy+'  /  '+d.name;
 let rows=[[t('有效步','Valid steps'),d.valid+' / '+d.bouts.reduce((a,b)=>a+b)],[t('结束横偏','End offset'),d.y_mm.toFixed(2)+' mm'],[t('全程最大偏航','Peak yaw'),d.peak_yaw_deg.toFixed(2)+'°'],[t('最大滑移','Peak slip'),d.slip_mm.toFixed(2)+' mm']];
 $('cards').innerHTML=rows.map(([s,v])=>'<div><small>'+s+'</small><strong>'+v+'</strong></div>').join('');
 let m=Math.ceil(Math.max(10,d.max_mid_mm,ref?.max_mid_mm||0)/5)*5,x=i=>70+i*654/d.pts.length,y=v=>125-102*v/m;
 let g='';
 for(let val of [m,0,-m])g+='<path d="M70 '+y(val)+'H724" stroke="'+(val?'#dee4e1':'#879d95')+'"/><text x="56" text-anchor="end" y="'+(y(val)+6)+'">'+val+'</text>';
 const line=(p,col,w)=>'<polyline stroke="'+col+'" stroke-width="'+w+'" fill="none" points="70,125 '+p.map((r,i)=>x(i+1)+','+y(r[3])).join(' ')+'"/>';
 if(ref)g+=line(ref.pts,'#d76e30',3)+'<text x="80" y="264" style="fill:#a44a1b">W10</text>';
 g+=line(d.pts,'#bcdad5',2)+line(d.pts.slice(0,n),'#087567',4)+'<circle r="7" fill="#087567" cx="'+x(n)+'" cy="'+y(a[3])+'"/><text x="724" y="264" text-anchor="end">'+d.policy+' · '+n+' / '+d.pts.length+'</text>';
 $('fig').innerHTML=g;$('step').textContent=n+' / '+d.pts.length;
 $('info').textContent=(a[0]/1000).toFixed(2)+' s   ·   '+t('横偏 ','Offset ')+a[3].toFixed(2)+' mm   ·   '+t('偏航 ','Yaw ')+a[2].toFixed(2)+'°';
 let note=[t('前进 ','Travel ')+d.x_mm.toFixed(1)+' mm · '+t('结束偏航 ','End yaw ')+d.yaw_deg.toFixed(2)+'°'];
 if(d.centers)note.push(t('凸条中心 ','Ridge centers ')+d.centers.join(' / ')+' mm');
 if(d.profile)note.push(t('坡面节点高度 ','Surface heights ')+d.profile.join(' → ')+' mm · '+t('间距 ','Pitch ')+d.dx+' mm');
 if(d.pulse)note.push(t('水平推力 ','Horizontal force ')+d.pulse[3]+' / '+d.pulse[4]+' N (x / y) · '+d.pulse[5]+' ms · '+t('恢复 ','Recovery ')+(d.recovery_ms?d.recovery_ms+' ms':'—'));
 if(d.catches.length)note.push(t('加速落脚触发时刻 ','Catch triggered at ')+d.catches.map(c=>c[0]+' ms').join(' / '));
 if(d.lane)note.push(t('验收上限为结束横偏 10 mm、结束偏航 1°、全程偏航 5°、落脚中点横偏 15 mm。','Limits for final offset, final yaw, peak yaw and touchdown midpoint offset are 10 mm, 1°, 5° and 15 mm.'));
 if(d.errors==='VN100')note.push(t('仅噪声来自外部实测，整机仍为仿真。','Only the additive gyro noise was recorded. The robot is simulated.'));
 if(d.seed)note.push(t('随机种子 ','Seed ')+d.seed+' · '+ (d.calibrated?t('已标定','Trimmed'):t('未标定','Untrimmed')));
 if(d.limit_ms)note.push(t('触及驱动上限 ','Drive saturation ')+d.limit_ms+' ms');
 if(d.tilt_deg>=10)note.push(t('倾角超限 ','Excess tilt ')+d.tilt_deg+'°');
 if(d.collision)note.push(t('碰撞 ','Collision ')+d.collision.join(' / '));
 if(d.drift!==undefined && d.drift!==null)note.push(t('每步偏移估计 ','Drift estimate per step ')+d.drift.toFixed(3)+' mm');
 if(d.fault)note.push(d.fault);$('note').innerHTML=note.join('<br>');
}
$('lang').onclick=()=>{en=!en;setup()};$('group').onchange=e=>{key=e.target.value;selected=data.find(d=>d.group===key).name;setup()};$('pick').onchange=e=>{selected=e.target.value;reset()};$('scrub').oninput=()=>{stop();draw()};
$('go').onclick=()=>{if(timer)return stop();let r=$('scrub');if(+r.value===+r.max)r.value=1;draw();$('go').textContent='Ⅱ';timer=setInterval(()=>{r.value=+r.value+1;draw();if(+r.value>=+r.max)stop()},450)};
setup();
</script></html>

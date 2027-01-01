"""Display the two local trajectory changes on their original time base."""
from feedback6c import Y
import visuals as v
from visuals import start,label,rect,dot,path,end,green,gray,ink,red,line
from shared import read
v.X=Y
start(954)
label(60,54,'ZM-01    /    DAY 6C     •     MuJoCo    /    66 mm',20,green,700)
label(60,119,'侧推发生得早和晚，如何分别恢复？',42,ink,700)
label(60,163,'Roll reserve and foot clearance in two separate 5 N, 80 ms push tests',23,gray)
for i,(name,c) in enumerate([('Day 6B',red),('Day 6C',green)]):
 x=1060+i*155;rect(x,63,30,5,c);label(x+40,73,name,21,c,700)
def chart(file,field,x0,x1,y0,y1,yticks,xticks,gate,origin,unit,mark,mode):
 rows=read(Y/file)
 x=lambda a:120+731*(a-x0)/(x1-x0)
 y=lambda b:origin+202-202*(b-y0)/(y1-y0)
 for t in yticks:
  path([120,851],[y(t)]*2,line,1);label(102,y(t)+6,str(t),18,gray,400,'end')
 for t in xticks:label(x(t),origin+231,t,18,gray,400,'middle')
 label(886,origin+231,'ms',17,gray)
 label(61,origin-20,unit,18,gray)
 path([120,851],[y(gate)]*2,ink,1.5,'6 5')
 label(865,y(gate)+5,str(gate)+unit,16)
 for version,c in [('old',red),('new',green)]:
  data=[(int(r['tick_ms']),float(r[field])) for r in rows if r['version']==version and x0<=int(r['tick_ms'])<=x1]
  assert all(y0<=value<=y1 for _,value in data),(min(v for _,v in data),max(v for _,v in data))
  path([x(t) for t,b in data],[y(b) for t,b in data],c,3.6)
  dot(x(mark),y(dict(data)[mark]),c)
label(60,227,'01   右髋横滚余量    /    Right hip roll reserve',25,ink,700)
chart('right-hip.csv','reserve_pct',6020,6070,0,22,[0,5,10,15,20],range(6020,6071,10),5,267,'%',6047,0)
label(953,293,'3.04%   →   5.38%',35,green,700)
label(953,340,'6,047 ms   •   307',20,gray)
label(953,389,'同一方向上限 1.523 N·m',22)
label(953,425,'Same directional torque cap',19,gray)
rect(60,536,1320,1,line)
label(60,596,'02   第四步右脚离地高度    /    Step 4 clearance',25,ink,700)
chart('step4.csv','right_low_mm',7520,7660,0,6,[0,2,3,4,6],range(7520,7661,20),3,636,'mm',7545,1)
label(953,660,'95 ms   →   100 ms',34,green,700)
label(953,706,'7,545 ms   •   809',20,gray)
label(953,752,'2.92 → 3.29 mm，提前一拍',22)
label(953,788,'One 5 ms tick earlier',19,gray)
label(60,919,'时间来自各自仿真起点。虚线为内部筛查门槛。   /   Each run uses its own clock. Dashed lines show screening limits.',19,gray)
end('push')

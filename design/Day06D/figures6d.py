"""Matched 1 ms reserve, showing the actual minimum of each curve."""
from feedback6d import OUT6 as Y
import visuals as v
from visuals import start,label,rect,dot,path,end,green,gray,ink,red,line
from shared import read
v.X=Y
start(980)
label(60,55,'ZM-01     /     DAY 6D      •      MuJoCo     /     66 mm',20,green,700)
label(60,120,'右膝和右踝的最小扭矩余量',44,ink,700)
label(60,164,'Minimum torque reserve   /   Same 1 ms physics clock and directional limits',23,gray)
for i,(name,c) in enumerate([('Day 6C',red),('Day 6D',green)]):
 x=1050+i*158;rect(x,65,30,5,c);label(x+40,75,name,21,c,700)
def panel(row,file,title,subtitle,x0,low,high,ys):
 origin=262+row*375
 label(60,origin-37,title,26,ink,700)
 x=lambda t:130+740*(t-x0)/30
 y=lambda u:origin+217-217*(u-low)/(high-low)
 for t in ys:
  path([130,870],[y(t)]*2,ink if t==5 else line,1.6,'6 4' if t==5 else '')
  label(110,y(t)+6,str(t)+'%',18,ink if t==5 else gray,400,'end')
 for t in range(x0,x0+31,5):label(x(t),origin+248,t,18,gray,400,'middle')
 label(918,origin+248,'ms',17,gray)
 minima=[]
 for ver,c in [('old',red),('new',green)]:
  a=[(int(r['tick_ms']),float(r['reserve_pct'])) for r in read(Y/file) if r['version']==ver]
  t,u=min(a,key=lambda p:p[1])
  b=[(x(t),y(u)) for t,u in a if x0<=t<=x0+30]
  assert all(origin<=o<=origin+217 for w,o in b)
  path(*zip(*b),c,3.5)
  minima.append((t,u,c))
 for t,u,c in minima:dot(x(t),y(u),c)
 (t0,u0,_),(t1,u1,_)=minima
 label(972,origin+26,subtitle,20,gray)
 label(972,origin+84,f'{u0:.4f}%  →  {u1:.4f}%',32,green,700)
 label(972,origin+134,f'{t0:,} ms  →  {t1:,} ms',22,ink)
 label(972,origin+194,f'比筛查线高 {u1-5:.4f} 个百分点',21,ink)
 label(972,origin+224,'Above the simulation threshold',17,gray)
panel(0,'knee.csv','01    右膝   /   Right knee','后推恢复   ·   5 N, 80 ms',5835,4.9,7.5,[5,5.5,6,6.5,7,7.5])
rect(60,551,1320,1,line)
panel(1,'ankle.csv','02    右踝俯仰   /   Right ankle pitch','锯齿路面   ·   ±2 mm',27070,3,17,[3,5,8,11,14,17])
label(60,946,'各图纵轴刻度不同，圆点表示各版本最低值。   /   Different scales. Dots mark minima. Simulation only.',19,gray)
end('loads')

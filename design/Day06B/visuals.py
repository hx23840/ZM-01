from shared import *
from html import escape
import subprocess,numpy as np
ink='#163344';gray='#526a78';green='#007569';red='#ba4522';sand='#f7f8f4';line='#cbd5d4';blue='#3456ae'
svg=[]
def start(h):
 svg.clear();svg.append(f'<svg xmlns="http://www.w3.org/2000/svg" width="1440" height="{h}" viewBox="0 0 1440 {h}"><rect width="1440" height="{h}" fill="{sand}"/>')
def label(x,y,t,size=21,c=ink,b=400,align='start'):
 svg.append(f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{b}" text-anchor="{align}" font-family="Arial,Hiragino Sans GB,sans-serif" fill="{c}">{escape(str(t))}</text>')
def rect(x,y,w,h,c):svg.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="3" fill="{c}"/>')
def dot(x,y,c):svg.append(f'<circle cx="{x}" cy="{y}" r="6" fill="{c}" stroke="white" stroke-width="2"/>')
def path(x,y,c,w=3,dash=''):
 pts=' '.join('%.2f,%.2f'%t for t in zip(x,y))
 svg.append(f'<polyline points="{pts}" stroke="{c}" stroke-width="{w}" stroke-linejoin="round" stroke-dasharray="{dash}" fill="none"/>')
def end(n):
 (X/(n+'.svg')).write_text('\n'.join(svg+['</svg>']))
 subprocess.run(['rsvg-convert','-w','1600','-o',str(X/(n+'.png')),str(X/(n+'.svg'))],check=True)
def bus():
 start(846);label(60,55,'ZM-01     /     I04     •     ESP32-S3     /     1 Mbps    8N1',19,green,700)
 label(60,117,'三路并行，最晚一次丢包还有多少时间？',43,ink,700)
 label(60,159,'Three independent links   /   Worst-position timeout   /   Model only',24,gray)
 for x,t,c in [(61,'同步写  Write',ink),(312,'请求  Read',blue),(531,'等待  Wait',line),(738,'回复  Reply',green),(957,'超时  Timeout',red),(1194,'共享  Guard','#c29953')]:
  rect(x,200,18,18,c);label(x+26,216,t,19)
 left=277;k=.215
 for i in range(6):
  x=left+i*1000*k;path([x,x],[271,659],line,1);label(x,260,str(i)+' ms',19,gray,400,'middle')
 for i,(name,sub) in enumerate([('UART1','左腿   Left'),('UART2','右腿   Right'),('UART0','上体   Upper'),('合并   Barrier','禁止更新   Inhibit')]):
  y=296+i*93
  label(60,y+16,name,23,ink,700);label(60,y+46,sub,18,gray)
  if i<3:
   at=0
   def put(n,c):
    nonlocal at
    rect(left+k*at,y,k*n-1,43,c);at+=n
   put(480,ink)
   for j in range(5):
    put(80,blue)
    if i==1 and j==4:put(1000,red)
    else:put(200,line);put(210,green)
   label(left+k*at+10,y+30,f'{at/1000:.2f}',21,ink,700)
  else:
   rect(left,y,k*3520,43,'#dde4e5');rect(left+3520*k,y,k*500,43,'#c29953')
   label(left+25,y+29,'等待最慢一路  /  Latest lane',20)
   label(left+3770*k,y+29,'0.50',20,'white',700,'middle')
   label(left+4510*k,y+29,'0.98 ms',23,green,700,'middle')
 path([left+4020*k]*2,[552,662],red,2,'6 5')
 label(60,704,'4.02 ms   /   5.00 ms',31,red,700)
 label(472,703,'三路共用 500 µs 处理预算，换向和等待按每次 200 µs。',23)
 label(60,761,'本拍已发送的指令无法撤回。禁止后续更新，恢复须人工确认。尚无实板抓包。',22)
 label(60,800,'Prior commands may persist. Inhibit new updates and require manual rearm. No hardware captures.',20,gray)
 end('schedule')
def plot():
 start(960)
 label(55,48,'ZM-01     /     G1     •     Q02      /      MuJoCo     •     1 ms',18,green,700)
 label(55,109,'66 mm 髋距下，双脚最接近时还剩多少空间？',41,ink,700)
 label(55,151,'Minimum foot clearance   /   Fixed 56 mm soles   /   Simulation only',23,gray)
 sets=[('0','W15',red),('candidate','±1.50 mm',blue),('midpoint','±1.625 mm',green)]
 curve=[]
 for tag,desc,c in sets:
  a=np.load(X/('t02_'+tag+'.npz'));t=a['tick'];v=a['gap'];mask=(t>=30900)&(t<=31750);curve.append((t[mask],v[mask]))
 top=math.ceil(max(max(v) for _,v in curve)/2)*2
 xx=lambda t:100+1180*(t-30900)/850
 yy=lambda v:532-(v/top)*280
 for i in range(0,top+1,2 if top<=14 else 4):
  path([100,1280],[yy(i)]*2,line,1);label(84,yy(i)+6,i,18,gray,400,'end')
 label(60,225,'mm',18,gray)
 for t in range(30900,31701,100):label(xx(t),560,f'{t/1000:.1f}',17,gray,400,'middle')
 label(1300,560,'s',18,gray)
 for i,((tag,desc,c),(t,v)) in enumerate(zip(sets,curve)):
  x=125+i*397;rect(x,195,30,6,c);label(x+45,206,desc+'    '+('%.3f mm'%min(v)),22,c,700)
  path(xx(t),yy(v),c,3);j=v.argmin();dot(xx(t[j]),yy(v[j]),c)
 path([100,1280],[yy(3)]*2,ink,1.5,'5 6');label(1290,yy(3)+6,'3 mm',19)
 label(60,612,'首步局部  /  First swing',22,ink,700);label(466,612,'鞋底、脚床、鞋头、鞋跟的包络下界  /  Lower bound across 16 pairs',19,gray)
 rect(55,637,1325,1,line)
 label(60,683,'全部 124 组  /  All 124 cases',24,ink,700)
 for x,name in [(478,'最窄  Min'),(686,'< 3 mm'),(861,'步行失败  Failed'),(1133,'限幅  Clipping')]:label(x,683,name,19,gray)
 table={r['trial']:r for r in read(X/'summary.csv')}
 for i,(_,desc,c) in enumerate(sets):
  y=732+i*48;r=table[['results0','candidate','midpoint'][i]]
  label(60,y,desc,22,c,700)
  for x,val in [(478,"%.3f mm"%float(r['min_mm'])),(686,r['below3_n']),(861,124-int(r['pass_n'])),(1133,r['clipping_ms']+' ms')]:label(x,y,val,23)
 rect(55,850,1325,1,line)
 label(60,892,'3 mm 是内部筛查值。保留原步行判据，单独报告扭矩余量。',21)
 label(60,928,'Provisional 3 mm screen. Original walking gates retained. Review actuator reserve separately.',19,gray)
 end('clearance')
if __name__=='__main__':
 bus()
 if (X/'summary.csv').exists():plot()

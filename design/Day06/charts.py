import diagrams
from diagrams import *
def loads():
 begin('C   /   Q03','同一颗舵机要承担哪些负载？   /   Leg loads','W15     /     124 runs     /     SIMULATION',1270)
 rows=read('leg-demand.csv')
 for j,(k,label,maximum) in enumerate([('peak_Nm','峰值 / Peak   N·m',1.6),('rms_Nm','整段 / RMS   N·m',.65),('speed_rad_s','速度 / Speed   rad/s',3.1),('reserve_pct','最低余量 / Min   %',30)]):
  x=367+j*302
  tx(x,214,label,23,grey)
  for i,r in enumerate(rows):
   y=265+45*i;v=float(r[k]);c=teal if j!=3 or v>=5 else red
   if not j:tx(54,y,r['joint'],24)
   box(x,y-14,161,12,line,line)
   box(x,y-14,161*v/maximum,12,c,c)
   tx(x+255,y,('%.2f' if j==3 else '%.3f')%v,22,c,'end')
 ln(50,712,1544,712)
 tx(52,765,'右膝  /  Right knee     ·     seed 1367     ·     1 ms',30)
 data=read(H/'knee_speed.csv')[7410:8011]
 for i,(k,label,scale,c) in enumerate([('speed_rad_s','|ω|    rad/s',3.2,teal),('output_Nm','|τ|    N·m',1.5,red)]):
  y=977+176*i;tx(52,y-100,label,26,c)
  tx(52,y-36,('%.3f'%abs(float(data[400][k]))),42,c)
  ln(255,y,1520,y)
  points=' '.join('%.2f,%.2f'%(255+j*2.1,y-abs(float(r[k]))/scale*144) for j,r in enumerate(data))
  diagrams.s.append(f'<polyline points="{points}" fill="none" stroke="{c}" stroke-width="4"/>')
  dot(1095,y-abs(float(data[400][k]))/scale*144,7,c)
 ln(1095,803,1095,1154,navy,1.5,'5 6')
 for j in (0,200,400,600):tx(255+j*2.1,1190,'%.3f s'%(float(data[j]['tick_ms'])/1000),20,grey,'middle')
 tx(53,1240,'上表各列极值可来自不同工况。下图取同一时刻的绝对值。 / Independent column extrema above. Synchronized magnitudes below.',21,grey)
 save('loads')
def timing():
 begin('D   /   I04','单总线的时间预算   /   UART timing','1 Mbps     /     8N1     /     W02 + W13',850)
 for i,r in enumerate(read('timing.csv')):
  y=305+100*i
  tx(52,y,str(r['axes'])+' axes   /   '+str(int(r['period_us'])//1000)+' ms',26)
  x=315;sc=52
  for field,c in [('write_us',navy),('request_us',teal),('success_reply_us','#6BAE9B')]:
   width=sc*int(r[field])/1000;box(x,y-31,width,38,c,c);x+=width
  end=315+sc*int(r['period_us'])/1000
  if end>x:box(x,y-31,end-x,38,line,line)
  else:box(end,y-31,x-end,38,red,red)
  ln(end,y-42,end,y+17,navy,3)
  tx(1530,y,'%.2f ms'%(int(r['best_slack_us'])/1000),26,teal if end>x else red,'end')
 tx(52,226,'负载 / Load',23,grey);tx(1530,226,'余量上界 / Max slack',22,grey,'end')
 for x,label,c in [(53,'写入 / Write',navy),(344,'请求 / Read request',teal),(693,'回复 / Reply','#6BAE9B'),(992,'余量 / Slack',line),(1265,'超时 / Overrun',red)]:
  box(x,667,31,21,c,c);tx(x+43,686,label,22,grey)
 tx(52,761,'仅计字节传输。换向、等待、计算和 IMU 尚未计入。',26)
 tx(52,807,'Wire time only. Turnaround, replies beyond wire time, compute and IMU costs remain unmeasured.',23,grey)
 save('timing')
if __name__=='__main__':loads();timing()

from pathlib import Path
import csv,json,sys,math,os
import numpy as np
D=Path(__file__).resolve().parent
P=D.parents[1]
H=D.parent/'W15-handoff'
E=P/'experiments'
W=E/'W15'
R=W/'results'
M=E/'W12'
B=E/'W13'
C='ST-3250-C001'
def read(p):
 with Path(p).open(encoding='utf-8-sig',newline='') as f:return list(csv.DictReader(f))
def js(p):return json.loads(p.read_text())
def write(n,rows):
 rows=list(rows);assert rows
 with (D/n).open('w',newline='',encoding='utf-8') as f:
  w=csv.DictWriter(f,list(rows[0]));w.writeheader();w.writerows(rows)
def rel(p):return str(p.relative_to(P))
def record(n):return js(R/'release'/(n+'.json'))
ax=read(H/'axes-124.csv')[:10]
names=[x['joint'] for x in ax]
fields={'peak_Nm':'torque','speed_rad_s':'max_rad_s','reserve_pct':'margin_pct','rms_Nm':'rms'}
def jobs():
 j={}
 for i,x in enumerate(ax):
  for k in fields:j.setdefault(x[k+'_case'],{}).setdefault(i,[]).append(k)
 return j
if not __debug__:raise RuntimeError('Assertions required')

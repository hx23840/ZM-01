# SPDX-License-Identifier: Apache-2.0
"""Guided straight-line sensitivity test, not a motor or spring model."""
import csv, numpy as np, mujoco as mj
from pathlib import Path
D=Path(__file__).resolve().parent
def S(x,a,b):
 v=max(0,min(1,(x-a)/(b-a)))
 return v*v*(3-2*v)
def trial(dt):
 m=mj.MjModel.from_xml_path(str(D/'D03.xml'))
 m.opt.timestep=dt
 d=mj.MjData(m)
 rows=[]
 for i in range(round(5.5/dt)):
  t=i*dt
  d.ctrl[:]=[.006*(S(t,.5,1.5)-S(t,3.9,4.9)),.10/.012*(S(t,1.75,2.25)-S(t,3.05,3.55))]
  mj.mj_step(m,d)
  if (i+1)%round(.005/dt):continue
  mj.mj_forward(m,d)
  contact={'drive':0,'caster':0,'padL':0,'padR':0}
  for j,c in enumerate(d.contact):
   w=np.zeros(6);mj.mj_contactForce(m,d,j,w)
   contact[m.geom(max(c.geom)).name]+=w[0]
  rows.append([d.time,d.qpos[0]*1000,d.qpos[2]*1000,(d.geom('padL').xpos[2]-.001)*1000,
    (d.geom('drive').xpos[2]-.012)*1000,contact['padL']+contact['padR'],contact['drive'],contact['caster'],d.actuator_force[0]])
 a=np.array(rows)
 assert np.isfinite(a).all()
 stand=(a[:,0]>.25)&(a[:,0]<.46);roll=(a[:,0]>1.75)&(a[:,0]<3.55)
 print('step',dt,'mass',sum(m.body_mass),'travel mm',round(a[-1,1]-a[0,1],4),
       'wheel gap mm',round(min(a[stand,4]),4),'pad gap mm',round(min(a[roll,3]),4),
       'min rear/front N',np.min(a[roll,6:8],axis=0).round(4),'peak lift N',round(max(abs(a[:,8])),4))
 assert min(a[stand,4])>2 and min(a[roll,3])>2 and min(a[roll,6])>0 and min(a[roll,7])>0
 assert a[-1,4]>2 and a[-1,5]>5 and 120<a[-1,1]<140
 return a
if __name__=='__main__':
 a=trial(.0005);b=trial(.00025)
 assert abs(a[-1,1]-b[-1,1])<.2
 with (D/'trace.csv').open('w',newline='') as f:
  w=csv.writer(f);w.writerow('seconds travel_mm stroke_mm pad_gap_mm wheel_gap_mm pad_N rear_N front_N lift_N'.split())
  w.writerows(a.round(6))

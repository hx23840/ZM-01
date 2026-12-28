# SPDX-License-Identifier: Apache-2.0
# ZM-01 D03. Dimensions in millimetres. Output hardware under CERN-OHL-W-2.0.
from pathlib import Path
import cadquery as cq
import math, csv, json
from itertools import combinations
from cadquery import exporters
import trimesh
D=Path(__file__).resolve().parent
cfg=json.loads((D/'geometry.json').read_text())
rear=cfg['drive_x']; cy=cfg['wheel_y']; pivot=cfg['kingpin_x']; front=pivot-cfg['trail']
G=[(x,y) for x in (-24,24) for y in (-33,33)]
deck=29; bore=cfg['seat']; gap=cfg['D_allowance']
C={'milk':'#f6ebd5','coal':'#34404a','dark':'#162733','steel':'#8ca4ae','orange':'#ff8028','teal':'#36aa9a','gold':'#e8aa45'}
def box(x,y,z,l,w,h,r=0):
 a=cq.Workplane('XY').box(l,w,h,centered=(True,True,False))
 if r:a=a.edges('|Z').fillet(r)
 return a.val().translate((x,y,z))
def cyl(x,y,z,d,h,side=False):
 return cq.Solid.makeCylinder(d/2,h,(x,y,z),(0,1,0) if side else (0,0,1))
def ring(x,y,z,d,i,h,side=False):
 return cyl(x,y,z,d,h,side).cut(cyl(x,y,z,i,h,side))
def hexagon(x,y,z,af,h,side=False):
 s=cq.Workplane('XY').polygon(6,af*2/math.sqrt(3)).extrude(h).val()
 if side:s=s.rotate((0,0,0),(1,0,0),-90)
 return s.translate((x,y,z))
def nut(x,y,z,af,d,h,side=False):
 return hexagon(x,y,z,af,h,side).cut(cyl(x,y,z,d,h,side))
def shaft(x,y,z,h,a=0):
 return cyl(x,y,z,3+2*a,h,True).cut(box(x+3.5+a,y+h/2,z-3,5,h+2,6))
def bolt(x,y,z,d,h,k,hd,side=False):
 return cyl(x,y,z,d,h,side).fuse(cyl(x,y-k if side else y,z if side else z-k,hd,k,side))
parts={}
def add(name,s,col,group='base',ex=(0,0,0)):
 assert s.isValid() and len(s.Solids())==1,name
 parts[name]=(s,col,group,ex)
def frame():
 a=box(0,0,deck,112,80,7,10)
 for x,y in G:a=a.cut(cyl(x,y,28,4.55,10))
 for x in [-12,12]:
  for y in [-15,15]:a=a.cut(cyl(x,y,28,3.5,10))
 a=a.cut(hexagon(0,0,28,10.45,6.3)).cut(cyl(0,0,28,6.65,10))
 a=a.cut(cyl(pivot,cy,28,bore,6)).cut(cyl(pivot,cy,28,12,10))
 # Rail slots for two 2.5 mm cable ties.
 for x in (rear-10,rear+10):
  for y in [-16,-3]:a=a.cut(box(x,y,27,3.4,4.2,11))
 for y in [-16,0]:
  a=a.cut(box(25,y-4,28,6,11,10,2))
 return a
def carriage():
 b=box(0,0,-1,18,66,8,3)
 for s in (-1,1):
  b=b.fuse(box(0,33*s,-1,104,12,8,4))
 for x,y in G:
  b=b.cut(cyl(x,y,-2,4.4,10)).cut(cyl(x,y,-2,8.4,5.4))
 return b.clean()
def cradle():
 a=box(rear,-10,15,16,24,14,1)
 return a.cut(box(rear,-10,14,10.4,28,4))
def fork():
 a=box(front+1.5,cy,22,19,19,5,3)
 for i in [-1,1]:
  a=a.fuse(box(front,cy+i*7,3,12,5,19,1.2))
 return a.cut(cyl(pivot,cy,14,11.4,8)).cut(cyl(pivot,cy,21,5.35,7)).cut(cyl(front,cy-12,8,5.35,24,True)).clean()
def coupon():
 a=box(0,0,0,78,30,5,3)
 for x,d in [(-25,16.05),(0,16.15),(25,16.25)]:a=a.cut(cyl(x,1,-1,d,7))
 for x,d in [(-25,.025),(0,.075),(25,.125)]:
  h=shaft(0,0,0,7,d).rotate((0,0,0),(1,0,0),90).translate((x,-11,-1))
  a=a.cut(h)
 return a.cut(cyl(-36,-11,-1,3,7))
add('01_deck',frame(),'milk',ex=(0,0,27))
add('02_sole',carriage(),'orange','lift',(0,0,-22))
add('03_saddle',cradle(),'coal',ex=(0,-7,5))
add('04_fork',fork(),'orange','cast',(5,0,-5))
add('05_hub',cyl(rear,cy-3.5,12,20,7,True).cut(shaft(rear,cy-4,12,8,gap)).cut(cyl(rear,cy-4,12,3.5,2.6,True)),'orange','drive',(0,20,0))
add('06_tread',ring(rear,cy-3.5,12,24,20,7,True),'dark','drive',(0,34,0))
# Nominal TPU and hub surfaces touch. Tune grip on the fit sample.
for s in [-1,1]:
 add('pad'+str(s),box(0,s*33,-3,100,10,2,3),'dark','lift',(0,0,-29))
# 10 x 12 x 26 mm envelope. Output boss and 3 mm D shaft.
add('gearmotor',box(rear,-10,6,10,26,12),'steel',ex=(0,-14,-4))
add('snout',cyl(rear,3,12,5,1,True),'gold',ex=(0,-14,-4))
add('Dshaft',shaft(rear,4,12,9).fuse(cyl(rear,4,12,3,2.1,True)).clean(),'steel','drive',(0,-14,-4))
for j,(x,y) in enumerate(G):
 def guide(n,shape,c,off):
  add(n+str(j),shape,c,'lift',(0,0,off))
 guide('M4x55_',bolt(x,y,3.4,4,55,4,7),'steel',-22)
 guide('retainer_',nut(x,y,7,7,4,3.2),'steel',-18)
 guide('stop_',ring(x,y,10.2,9,4.6,12.8),'coal',-12)
 # Springs are checked using annular envelopes.
 guide('washer_',ring(x,y,51,9,4.3,.8),'steel',40)
 guide('locknut_',nut(x,y,51.8,7,4,5),'steel',43)
add('07_stop',parts.pop('stop_0')[0],'coal','lift',(0,0,-12))
add('M6_nut',nut(0,0,29.3,10,6,5),'steel',ex=(0,0,13))
add('M6x35',cyl(0,0,7,6,35).fuse(cyl(0,0,42,10,6)),'gold','lift',(0,0,48))
add('08_limit',ring(0,0,36,12,6.5,6),'orange',ex=(0,0,35))
add('pivot625',ring(pivot,cy,29,16,5,5),'steel',ex=(5,0,15))
add('09_bush',ring(pivot,cy,27,8,5.3,2),'coal','cast',(5,0,6))
add('10_bush',ring(pivot,cy,34,8,5.3,3),'coal',ex=(5,0,32))
add('M5x25_pivot',bolt(pivot,cy,22,5,25,2.75,9.5),'steel','cast',(5,0,-5))
add('kingnut',nut(pivot,cy,37,8,5,5),'steel','cast',(5,0,40))
add('front625',ring(front,cy-2.5,8,16,5,5,True),'steel','roll',(5,0,-13))
for s in [-1,1]:
 add('axle_bush'+str(s),ring(front,cy+3.5*s-1,8,8,5.3,2,True),'coal','cast',(5,s*6,-13))
add('axlenut',nut(front,cy+9.5,8,8,5,5,True),'steel','cast',(5,17,-13))
add('M5x25_axle',bolt(front,cy-9.5,8,5,25,2.75,9.5,True),'steel','cast',(5,-22,-13))
add('00_coupon',coupon(),'milk','test')
def posed(lift=0,yaw=0,exploded=False):
 for name,(s,c,g,ex) in parts.items():
  if g=='test':continue
  if g=='lift':s=s.translate((0,0,lift))
  if g in ['cast','roll'] and yaw:s=s.rotate((pivot,cy,0),(pivot,cy,1),yaw)
  if exploded:s=s.translate(ex)
  yield name,s,c,g
 for j,(x,y) in enumerate(G):
  yield 'spring_envelope_'+str(j),ring(x,y,36+(33 if exploded else 0),8,6.8,15+lift),'teal','spring'
 for j,y in enumerate([-16,-3]):
  band=box(rear,y,5,21,2.5,32).cut(box(rear,y,6,19,4,30))
  if not exploded:yield 'tie_band_'+str(j),band,'dark','fixed'

def build():
 rows=[]
 for name,(s,c,g,ex) in sorted(parts.items()):
  if not name[0].isdigit():continue
  exporters.export(s,str(D/'step'/(name+'.step')))
  if name=='06_tread':
   # Free-state TPU bore, pre-stretched over 20 mm hub in the assembly.
   s=ring(rear,cy-3.5,12,23.7,19.6,7,True)
   exporters.export(s,str(D/'step'/(name+'.step')))
  if name in ['01_deck','03_saddle','04_fork']:s=s.rotate((0,0,0),(1,0,0),180)
  if name in ['05_hub','06_tread']:s=s.rotate((0,0,0),(1,0,0),90)
  b=s.BoundingBox()
  s=s.translate((-(b.xmin+b.xmax)/2,-(b.ymin+b.ymax)/2,-b.zmin))
  path=D/'print'/(name+'.stl')
  exporters.export(s,str(path),tolerance=.015,angularTolerance=.08)
  mesh=trimesh.load_mesh(path)
  assert mesh.is_volume and len(mesh.split())==1,name
  rows.append([name,*(round(a,2) for a in mesh.extents),round(mesh.volume/1000,3)])
 with (D/'print-check.csv').open('w') as f:
  out=csv.writer(f);out.writerow(['part','X_mm','Y_mm','Z_mm','solid_cm3']);out.writerows(rows)
 for h in [0,6]:
  a=cq.Assembly(name='D03')
  for name,s,col,g in posed(h):
   a.add(s,name=name,color=cq.Color(C[col]))
  a.export(str(D/('rolling.step' if h else 'standing.step')))
if __name__=='__main__':build()

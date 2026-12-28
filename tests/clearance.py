# SPDX-License-Identifier: Apache-2.0
import sys,math
from pathlib import Path
from itertools import combinations
root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root/'hardware'))
from design import *
def clash(a,b):
 p,q=a.BoundingBox(),b.BoundingBox()
 if any(min(getattr(p,k+'max'),getattr(q,k+'max'))-max(getattr(p,k+'min'),getattr(q,k+'min'))<1e-5 for k in 'xyz'):return 0.
 return abs(a.intersect(b).Volume())
ref=list(posed())
hits=[]
def test(a,b):
 n,s,_,_=a;m,t,_,_=b
 overlap=clash(s,t)
 if overlap>1e-4:hits.append((n,m,round(overlap,4)))
for a,b in combinations(ref,2):test(a,b)
print('Initial intersections',hits,flush=True)
assert not hits
# Sweep each translating rigid part over its entire vertical stroke by
# checking 13 exact CAD poses. Exclude unchanged pairs.
for j in range(1,13):
 state=list(posed(j*.5))
 for a in state:
  if a[3] in ('lift','spring'):
   for b in state:
    if b[3] not in ('lift','spring') or (a[3]=='lift' and b[3]=='spring'):test(a,b)
assert not hits,hits
# Bound the swept footprint by a circle enclosing every planar AABB corner.
# This overbounds the true swept volume including all fasteners.
radius=0
for n,s,c,g in ref:
 if g not in ('roll','cast'):continue
 b=s.BoundingBox()
 radius=max(radius,*(math.hypot(x-pivot,y-cy) for x in (b.xmin,b.xmax) for y in (b.ymin,b.ymax)))
margin=27-cy-radius
assert margin>0 and pivot-radius>9
for yaw in range(15,360,15):
 state=list(posed(6,yaw))
 for a in state:
  if a[3] in ('roll','cast'):
   for b in state:
    if b[3] not in ('roll','cast'):test(a,b)
assert not hits,hits
for h,f in [(0,'standing'),(6,'rolling')]:
 solids=cq.importers.importStep(str(D/(f+'.step'))).solids().vals()
 assert all(s.isValid() for s in solids)
 assert len(solids)==len(list(posed(h)))
 assert abs(sum(s.Volume() for s in solids)-sum(s.Volume() for _,s,_,_ in posed(h)))<.1
 print(f,len(solids),'valid solids')
print('CAD interference: 13 lift poses, 24 fork angles, 0 positive-volume pair overlaps above 0.0001 mm^3.')
print('Swept fork radius bound %.2f mm; min rail gap bound %.2f mm.'%(radius,margin))

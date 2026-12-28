# SPDX-License-Identifier: Apache-2.0
from pathlib import Path
import trimesh, numpy as np
root=Path(__file__).resolve().parents[1]/'hardware'
layout=[(1,-33,44),(2,-33,-44),(3,52,66),(4,52,32),(5,52,-1),(8,52,-32),(10,52,-56)]
layout += [(7,79,y) for y in [65,45,25,5]]+[(9,79,y) for y in [-16,-36,-56]]
out=[]
for j,x,y in layout:
 p=next((root/'print').glob('%02d_*.stl'%j))
 s=trimesh.load_mesh(p)
 s.apply_translation([x,y,0])
 assert abs(s.bounds[0,2])<.001
 assert abs(s.bounds[:,:2]).max()<100
 for m in out:
  assert ((m.bounds[0,:2]-s.bounds[1,:2]>4)|(s.bounds[0,:2]-m.bounds[1,:2]>4)).any()
 out.append(s)
plate=trimesh.util.concatenate(out)
dest=root/'rigid-plate.stl'
plate.export(dest)
check=trimesh.load_mesh(dest)
assert check.is_volume and len(check.split())==14
print(len(check.split()),'solids',check.extents.round(2),'mm')

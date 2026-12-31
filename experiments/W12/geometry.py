"""Read W08 STEP directly, identify solids by measured COM and volume, return link-local triangles."""
from pathlib import Path
import csv, sys, json
import numpy as np
import cadquery as cq
from OCP.BRepAdaptor import BRepAdaptor_Surface

ROOT=Path(__file__).resolve().parent
W08=ROOT.parent/'W08'
sys.path.insert(0,str(W08))
from skeleton import frames

def extract(revised=False):
    source=ROOT if revised else W08
    out=ROOT/'results'
    if revised:out=out/'revised' 
    f=frames()
    parts=json.loads((source/'model/parts.json').read_text())
    center=np.array([f[r['link']][0]+f[r['link']][1]@r['com'] for r in parts])
    mm3=np.array([r['mm3'] for r in parts])
    solids=cq.importers.importStep(str(source/'cad'/('ZM01-W12.step' if revised else 'ZM01-W08.step'))).val().Solids()
    assert len(solids)==len(parts)==481
    meshes={}
    cylinders=[]
    for solid in solids:
        distance=np.linalg.norm(center-solid.Center().toTuple(),axis=1)
        match=np.where((distance<.01)&np.isclose(mm3,solid.Volume(),rtol=.0001,atol=.01))[0]
        if len(match)!=1:
            i=distance.argmin()
            raise RuntimeError((match,parts[i]['part'],distance[i],mm3[i],solid.Volume()))
        part=parts[match.item()]
        name=part['part']
        assert name not in meshes
        o,R=f[part['link']]
        if name.endswith('cradle') or '_M2_' in name or name=='neck_mount':
            for face in solid.Faces():
                if face.geomType()!='CYLINDER':continue
                cyl=BRepAdaptor_Surface(face.wrapped).Cylinder()
                n=np.array(cyl.Axis().Direction().Coord())@R
                k=abs(n).argmax()
                if abs(n[k])<.999999:continue
                centerline=(np.array(cyl.Location().Coord())-o)@R
                points=np.array([p.toTuple() for p in face.Vertices()])
                z=((points-o)@R)[:,k]
                centerline[k]=0
                cylinders.append([name,k,*centerline,cyl.Radius()*2,min(z),max(z)])
        if revised and name not in json.loads((ROOT/'results/revision.json').read_text()):
            meshes[name]=None
            continue
        v,idx=solid.tessellate(.015,.12)
        meshes[name]=((np.array([x.toTuple() for x in v])-o)@R)[np.array(idx)].astype('f4')
    with (out/'cylinders.csv').open('w',newline='') as f:
        w=csv.writer(f)
        w.writerow('part axis x y z diameter lo hi'.split())
        w.writerows(cylinders)
    np.savez_compressed(out/'surfaces.npz',**{k:v for k,v in meshes.items() if v is not None})
    print(len(meshes),'parts',len(cylinders),'cylinders')

if __name__=='__main__':extract('--revised' in sys.argv)

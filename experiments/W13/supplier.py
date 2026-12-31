"""Audit the exact distributor file by hash. Measured axes only. No part substitution."""
import hashlib,sys,json
from pathlib import Path
import cadquery as cq
from OCP.BRepAdaptor import BRepAdaptor_Surface

URL='https://robotopian.com/cdn/shop/files/st-3250m-20211119-B.stp?v=10063011385152634700'
SHA='4182ac210720ac5d0a0724aaf29d0d5fbfa58c98439a1431cbaabb80ac6ac201'
def audit(p):
    blob=p.read_bytes()
    if hashlib.sha256(blob).hexdigest()!=SHA:raise ValueError('Review a different source separately')
    assembly=blob.split(b"FILE_NAME('")[1].split(b"'")[0].decode()
    solids=cq.importers.importStep(str(p)).val().Solids()
    b=solids[11].BoundingBox()
    x0=round(.5*(b.xmin+b.xmax),4)
    axes={}
    for side,i in [('drive',0),('rear',1)]:
        centres=set()
        for face in solids[i].Faces():
            if face.geomType()!='CYLINDER':continue
            surf=BRepAdaptor_Surface(face.wrapped).Cylinder()
            x,y,z=surf.Location().Coord()
            if abs(abs(surf.Axis().Direction().Y())-1)<1e-5 and abs(surf.Radius()-.8)<1e-5 and abs(abs(z)-10.25)<.001:
                centres.add((round(x-x0,4),round(z,4)))
        assert len(centres)==4
        axes[side]=sorted(centres)
    return dict(url=URL,sha256=SHA,header=assembly,solids=len(solids),shaft_x_mm=x0,
        relative_uv_mm=axes,status='REFERENCE_ONLY_MODEL_MISMATCH')
if __name__=='__main__':
    result=audit(Path(sys.argv[1]))
    print(result)
    (Path(__file__).resolve().parent/'results/supplier.json').write_text(json.dumps(result,indent=2)+'\n')

"""Candidate B. Thicker ankle-pitch ears and longer M2 screws. Never write W08."""
from geometry import ROOT, W08, frames, cq, np, json
from design import tensor, location
from parts import bolt, drilled, box, pair
import shutil

def build():
    parts=json.loads((W08/'model/parts.json').read_text())
    f=frames()
    loc={k:location(v) for k,v in f.items()}
    center=np.array([f[r['link']][0]+f[r['link']][1]@r['com'] for r in parts])
    mm3=np.array([r['mm3'] for r in parts])
    solids=cq.importers.importStep(str(W08/'cad/ZM01-W08.step')).val().Solids()
    objects={}
    for solid in solids:
        d=np.linalg.norm(center-solid.Center().toTuple(),axis=1)
        i=np.where((d<.01)&np.isclose(mm3,solid.Volume(),rtol=.0001,atol=.01))[0].item()
        objects[parts[i]['part']]=solid
    assert len(objects)==481
    changes={}
    for h in 'LR':
        key=h+'_shin_cradle'
        pose=loc[h+'_knee']
        old=objects[key].moved(pose.inverse)
        pad=drilled(box(0,18.5,-71,30,1,9),1,[(x,18.5,-71) for x in [-10.25,10.25]],1.35,4)
        changes[key]=old.fuse(pad).clean()
        for side in (-1,1):
            k=pair(h+'_M4_M2',side)
            changes[k]=bolt(1,19,1,29,side*10.25,6,1,1.85,1.25).rotate((0,0,0),(0,1,0),-90).translate((0,0,-100))
    report={}
    for k,s in changes.items():
        r=next(r for r in parts if r['part']==k)
        V,c,I=tensor(s)
        assert s.isValid() and len(s.Solids())==1
        g=r['g']*V/r['mm3']
        report[k]=dict(delta_g=g-r['g'],delta_mm3=V-r['mm3'],overlaps={})
        r.update(com=c.tolist(),mm3=V,g=g,I=(I*g/V).tolist())
        objects[k]=s.moved(loc[r['link']])
        path=str(ROOT/'cad'/(k+'.step'))
        cq.exporters.export(s,path)
        re=cq.importers.importStep(path).val()
        assert re.isValid() and abs(re.Volume()-V)<.01
    bounds={k:v.BoundingBox() for k,v in objects.items()}
    for k in changes:
        a=bounds[k]
        for other,b in bounds.items():
            if k==other:continue
            if any(getattr(a,x+'max')<=getattr(b,x+'min')+1e-6 or getattr(b,x+'max')<=getattr(a,x+'min')+1e-6 for x in 'xyz'):continue
            V=objects[k].intersect(objects[other]).Volume()
            if V>.001:report[k]['overlaps'][other]=V
    print(report,flush=True)
    (ROOT/'results/revision.json').write_text(json.dumps(report,indent=2))
    assert not any(v['overlaps'] for v in report.values())
    (ROOT/'model/parts.json').write_text(json.dumps(parts))
    shutil.copyfile(W08/'model/wire_estimate.json', ROOT/'model/wire_estimate.json')
    assembly=cq.Assembly(name='ZM01_W12')
    for r in parts:
        k=r['part']
        assembly.add(objects[k],name=k,color=cq.Color(*[v/255 for v in bytes.fromhex(r['color'])]))
    path=str(ROOT/'cad/ZM01-W12.step')
    assembly.export(path)
    solids=cq.importers.importStep(path).val().Solids()
    assert len(solids)==481 and all(s.isValid() for s in solids)
    print('481 solids reimported')

if __name__=='__main__':build()

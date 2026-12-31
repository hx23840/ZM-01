"""Cross-check STEP cylinder stacks and explicitly separate case and disc fasteners."""
from pathlib import Path
import sys, csv, math, json
ROOT=Path(__file__).resolve().parent
B=ROOT.parent/'W12/results/revised'
sys.path.insert(0,str(ROOT.parent/'W12'))
import mounts
mounts.OUT=B

def inventory():
    cylinders=list(csv.DictReader((B/'cylinders.csv').read_text().splitlines()))
    for r in mounts.axes():
        machine=r['model']=='ST-3250-C001'
        screw=r['screw']
        head,=[c for c in cylinders if c['part']==screw and abs(float(c['diameter'])-3.7)<1e-5]
        drive=r['axis']!='neck'
        yield dict(axis=r['axis'],cad_id=screw,model=r['model'],support=r['support'],
            face='drive' if drive else 'rear',thread='M2.0' if machine else 'PA2.0',
            candidate_length_mm=r['length_mm'],grip_mm=r['thickness_mm'],
            projection_mm=r['protrusion_mm'],head_OD_envelope_mm=3.7,
            head_height_envelope_mm=round(float(head['hi'])-float(head['lo']),4),
            hole_mm=2.7,far_row_reference_mm=r['row_mm'],pitch_reference_mm=20.5,
            axial_shafts='25T / rear 6' if drive else '25T only',
            release='HOLD')
def retainers():
    parts={p['part'] for p in json.loads((ROOT.parent/'W12/model/parts.json').read_text())}
    for name in sorted(k for k in parts if k.endswith('_keeper')):
        front='_out_' in name
        upper=name.startswith('neck') or any(k in name for k in ('elbow','shoulder'))
        bolts=[name.replace('keeper','M3_'+str(i)) for i in range(4)]
        assert all(b in parts for b in bolts)
        yield dict(cad_id=name,model='ST-3215-C018' if upper else 'ST-3250-C001',
            face='drive' if front else 'rear',center_thread='PA3.0' if upper and not front else 'M3.0',
            drawing_length_mm=6 if front else 5 if upper else 'UNKNOWN',
            proxy_length_mm=6,disc_bolts=' '.join(bolts),disc_PCD_mm=14,
            disc_thread='4xM3',disc_OD_mm=19.95,disc_total_mm=4.5 if front else 3.1,
            rim_mm=2.5 if front else 2.1,peripheral_screw_proxy_mm=5 if front else 6,
            nominal_grip_mm=3 if front else 4.1,nominal_insertion_mm=2 if front else 1.9,
            nominal_rim_remaining_mm=.5 if front else .2,release='HOLD')

def save(p,rows):
    rows=list(rows)
    with p.open('w',newline='') as f:
        w=csv.DictWriter(f,list(rows[0]))
        w.writeheader()
        w.writerows(rows)

def template():
    for item in inventory():
        yield dict(screw=item['cad_id'],model=item['model'],lot='',actual_thread='',
            **dict.fromkeys(mounts.FIELDS,''),head_od_max='',head_height_max='',
            plug_seated='',free_rotation='',thread_verified='')

def check(rows):
    expected={r['cad_id']:r for r in inventory()}
    if sorted(r['screw'] for r in rows)!=sorted(expected):raise ValueError('Expected each of 30 CAD IDs once')
    for r in rows:
        ref=expected[r['screw']]
        if ref['model']!=r['model']:raise ValueError(r['screw'])
        out=mounts.assess(r)
        wrong=r['actual_thread'] and r['actual_thread']!=ref['thread']
        flags=[r[k] for k in ('plug_seated','free_rotation','thread_verified')]
        if any(f not in ('','yes','no') for f in flags):raise ValueError(flags)
        missing=not r['actual_thread'] or '' in flags
        for a,b in [('head_od_max','head_OD_envelope_mm'),('head_height_max','head_height_envelope_mm')]:
            if not r[a]:missing=True
            else:
                value=float(r[a])
                if not math.isfinite(value) or value<=0:raise ValueError(a)
                wrong=wrong or value>ref[b]
        if wrong or 'no' in flags:out['status']='MISMATCH'
        elif missing and out['status']=='REVIEW':out['status']='MISSING'
        yield dict(screw=r['screw'],lot=r['lot'],**out)

if __name__=='__main__':
    if len(sys.argv)==1:
        save(ROOT/'model/case_fasteners.csv',inventory())
        save(ROOT/'model/retainers.csv',retainers())
        f=ROOT/'inspection.csv'
        if not f.exists():save(f,template())
    else:
        rows=list(check(list(csv.DictReader(Path(sys.argv[1]).open()))))
        w=csv.DictWriter(sys.stdout,'screw lot status radial_mm bottom_mm thread_mm journal_mm'.split())
        w.writeheader()
        w.writerows(rows)

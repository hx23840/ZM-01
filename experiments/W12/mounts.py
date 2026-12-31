"""Check nominal STEP axes, projected hole error, stack depth and incoming inspection."""
from pathlib import Path
import csv, math, sys
from replay12 import OUT, REVISED, write_csv

# part tag, pivot, output axis, mounting screw row relative to pivot, printed support
ROWS=[
    ('M1','hip_roll',0,29,'roll_cradle'),('M2','hip_pitch',1,-29,'thigh_cradle'),
    ('M3','knee',1,-71,'thigh_cradle'),('M4','ankle_pitch',1,-71,'shin_cradle'),
    ('M5','ankle_roll',0,-29,'foot_cradle'),('shoulder','shoulder',1,-29,'arm_cradle'),
    ('elbow','elbow',1,-61,'arm_cradle'),('neck','neck',2,32.75,'neck_mount')]
FIELDS='hole_min shank_max abs_du abs_dv grip_min grip_max screw_min screw_max usable_min entry_loss_max shaft_max bore_min'.split()

def axes():
    cylinders=list(csv.DictReader((OUT/'cylinders.csv').open()))
    result=[]
    for tag,axis,k,u,support in ROWS:
        for h in ([''] if k==2 else ['L_','R_']):
            pair=[]
            for suffix in ('a','b'):
                name=h+tag+'_M2_'+suffix
                def match(part,d):
                    return [c for c in cylinders if c['part']==part and int(c['axis'])==k and abs(float(c['diameter'])-d)<1e-5]
                bolt,=match(name,2)
                coords=['yz','xz','yx'][k]
                def pos(c):return [float(c[j]) for j in coords]
                v,z=pos(bolt)
                pair.append(v)
                error=math.hypot(abs(v)-10.25,z-u)
                holes=sorted([c for c in match(h+support,2.7) if math.dist(pos(c),pos(bolt))<1e-5],key=lambda c:float(c['lo']))
                assert holes and error<1e-5
                lo=float(holes[0]['lo'])
                hi=float(holes[-1]['hi'])
                assert all(abs(float(a['hi'])-float(b['lo']))<1e-5 for a,b in zip(holes,holes[1:]))
                length=float(bolt['hi'])-float(bolt['lo'])
                seat=float(bolt['lo' if k==2 else 'hi'])
                assert abs(seat-(lo if k==2 else hi))<1e-5 and abs(length-(hi-lo)-3)<1e-5
                result.append(dict(axis=h+axis,screw=name,support=h+support,
                    model='ST-3250-C001' if tag.startswith('M') else 'ST-3215-C018',
                    row_mm=32.75 if k==2 else 29,axis_error_mm=round(error,7),
                    thickness_mm=round(hi-lo,5),length_mm=round(length,5),
                    protrusion_mm=round(length-hi+lo,5),nominal_radial_mm=.35))
            assert abs(sum(pair))<1e-5
    assert len(result)==30
    return result

def assess(row):
    fields=FIELDS[:-2] if row['screw'].startswith('neck_') else FIELDS
    if any(not str(row.get(k) or '').strip() for k in ['lot',*fields]):return dict(status='MISSING')
    v={k:float(row[k]) for k in fields}
    if not all(math.isfinite(a) and a>=0 for a in v.values()):raise ValueError(row['screw'])
    for key in ['hole_min','shank_max','grip_min','screw_min','usable_min','shaft_max','bore_min']:
        if key in v and v[key]<=0:raise ValueError(key)
    for key in ['grip','screw']:
        if v[key+'_min']>v[key+'_max']:raise ValueError(key)
    margins=dict(radial_mm=(v['hole_min']-v['shank_max'])/2-math.hypot(v['abs_du'],v['abs_dv']),
        bottom_mm=v['usable_min']-v['screw_max']+v['grip_min'],
        thread_mm=v['screw_min']-v['grip_max']-v['entry_loss_max'])
    if 'bore_min' in v:margins['journal_mm']=(v['bore_min']-v['shaft_max'])/2
    return dict(status='OUT_OF_BUDGET' if min(margins.values())<=1e-9 else 'REVIEW',**margins)

def inspect(rows,reference):
    if sorted(r['screw'] for r in rows)!=sorted(r['screw'] for r in reference):
        raise ValueError('Missing, duplicate or unknown mount')
    expected={r['screw']:r['model'] for r in reference}
    for row in rows:
        if row['model']!=expected[row['screw']]:raise ValueError(row['screw'])
        yield dict(screw=row['screw'],lot=row['lot'],**assess(row))

if __name__=='__main__':
    mounts=axes()
    if '--input' in sys.argv:
        path=Path(sys.argv[sys.argv.index('--input')+1])
        results=list(inspect(list(csv.DictReader(path.open())),mounts))
        w=csv.DictWriter(sys.stdout,'screw lot status radial_mm bottom_mm thread_mm journal_mm'.split())
        w.writeheader()
        w.writerows(results)
    else:
        write_csv('mounts.csv',mounts)
        if not (OUT/'inspection.csv').exists():
            write_csv('inspection.csv',[dict(screw=r['screw'],model=r['model'],lot='',**dict.fromkeys(FIELDS,'')) for r in mounts])

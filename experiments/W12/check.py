"""Offline verification of the frozen Day 5 comparisons. No CAD package required."""
from replay12 import AXES, ROOT, RECORDS, OUT, csv, np, json, mj, write_csv, sys
from mounts import axes, assess, inspect, FIELDS
import mounts

B=OUT/'revised'
C=OUT/'limited'
def read(f):return list(csv.DictReader(f.open()))
def log(folder,name):return json.loads((folder/(name+'.json')).read_text())

def evidence():
    table=read(C/'comparison.csv')
    assert len({r['name'] for r in table})==len(table)==100
    rated=mj.MjModel.from_xml_path(str(ROOT/'model/flat.xml'))
    assert abs(rated.body_mass.sum()-2.76907493)<1e-7
    assert len(log(ROOT/'model','parts'))==481
    delta=log(OUT,'revision')
    assert len(delta)==6 and not any(x['overlaps'] for x in delta.values())
    assert abs(sum(x['delta_g'] for x in delta.values())-.424655)<1e-5
    for folder in [OUT,B]:
        mounts.OUT=folder
        ref=axes()
        assert len(ref)==30
        for m in ref:
            assert m['thickness_mm']==(3 if m['axis'].endswith('knee') or
                (folder==B and m['axis'].endswith('ankle_pitch')) else 2)
        form=read(folder/'inspection.csv')
        assert all(r['status']=='MISSING' for r in inspect(form,ref))
        try:list(inspect(form[:-1],ref))
        except ValueError:pass
        else:raise RuntimeError('Incomplete inspection accepted')
    synthetic=dict(lot='test',screw='example',**dict(zip(FIELDS,[2.7,2,.1,.1,3,3,6,6,4,.2,6,6.05])))
    assert assess(synthetic)['status']=='REVIEW'
    for field,value in [('abs_du',.4),('usable_min',3),('entry_loss_max',3),('shaft_max',6.06)]:
        assert assess({**synthetic,field:value})['status']=='OUT_OF_BUDGET'
    try:assess(dict(synthetic,abs_du='nan'))
    except ValueError:pass
    else:raise RuntimeError('NaN accepted')
    cases=[]
    for row in table:
        name=row['name']
        a,b,c=[log(folder,name) for folder in (RECORDS,B,C)]
        assert a['settings']==b['settings']
        assert c['settings']==dict(b['settings'],balance={**b['settings'].get('balance',{}),'cap':2.})
        for tag,r in zip('ABC',(a,b,c)):
            for key,val in row.items():
                if key.endswith('_'+tag):assert str(r.get(key[:-2],''))==val,(name,key)
        assert a['pass']==(row['group']!='cap') and b['pass']==(name!='holdout_1')
        cfg=c['settings']
        assert c['pass'] and c['stood'] and not c['fault'] and not c['collision']
        assert c['tilt_deg']<10 and c['slip_mm']<=3 and not c['limit_ms'] and not c['invalid']
        assert sum(cfg['bouts'])==len(c['steps'])==c['valid']
        assert all(s['ok'] and s['leg']=='LR'[i%2] and s['air_ms']>=100 and s['advance_mm']>=10
                   for i,s in enumerate(c['steps']))
        assert all(s['ok'] and s['drift_mm']<1 for s in c['stops'])
        if cfg.get('lane'):
            assert abs(c['y_mm'])<=10 and abs(c['yaw_deg'])<=1 and c['peak_yaw_deg']<=5 and c['max_mid_mm']<=15
        if 'pulse' in cfg:assert c['force_ms']==80 and c['recovery_ms']<=2500
        if 'past_mm' in c:assert c['past_mm']>0 and c['ridge_contact']
        cases.append(c)
    envelope=[]
    for i,axis in enumerate(AXES):
        r=dict(axis=axis)
        for f in ['torque','rms','max_rad_s']:
            x=max(cases,key=lambda c:c[f][i])
            r[f]=x[f][i]
            r[f+'_case']=x['settings']['name']
        envelope.append(r)
    if '--export' in sys.argv:write_csv('envelope.csv',envelope)
    assert read(OUT/'envelope.csv')==[{k:str(v) for k,v in r.items()} for r in envelope]
    for directory,count in [(B,7),(C,8)]:
        rows=read(directory/'loads.csv')
        assert len(rows)==count*15
        for r in rows:
            i=AXES.index(r['axis'])
            sample=log(directory,r['case'])
            assert abs(float(r['peak_Nm'])-sample['torque'][i])<1e-6
            assert abs(float(r['rms_Nm'])-sample['rms'][i])<1e-6
            assert abs(float(r['bearing_MPa'])-float(r['M2_N'])/(6 if r['axis'].endswith(('knee','ankle_pitch')) else 4))<1e-6
        base=read(directory/'harness.csv')
        guide=read(directory/'guided.csv')
        assert len(base)==count*19 and len(guide)==count*4
        assert all(int(t['overlap_poses'])==0 and float(t['required_mm'])<=float(t['budget_mm']) for t in base+guide)
        assert min(float(r['gap_mm']) for r in guide)>.5499
    slip=lambda root:max(float(r['slip']) for r in read(root/'contact.csv') if r['step']=='10')
    assert slip(B)>3 and abs(slip(C)-.92)<.001
    k=read(C/'knee.csv')
    assert len(k)==8 and k[1]['pass']=='True' and k[2]['pass']=='False' and int(k[2]['knee_limit_ms'])==1
    print('OK | 300 records / 30 screw positions / 120 selected joint traces / 19 branches / 8 knee cases')

if __name__=='__main__':evidence()

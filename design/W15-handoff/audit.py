"""Read-only evaluation of existing runs. No controller changes or parameter search."""
from pathlib import Path
import csv,json,sys,math,itertools
import numpy as np
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
EXP=ROOT/'experiments'
W=EXP/'W15'
R=W/'results'
def read(f):
    with f.open(newline='',encoding='utf-8-sig') as src:return list(csv.DictReader(src))
def out(f,rows):
    with (HERE/f).open('w',newline='') as dst:
        w=csv.DictWriter(dst,list(rows[0]));w.writeheader();w.writerows(rows)
def t02():
    v=json.loads((HERE/'T02.json').read_text())
    raw=read(HERE/'T02.csv')
    assert [int(x['tick_ms']) for x in raw]==list(range(5,v['time_ms']+1,5))
    a={k:np.array([float(x[k]) for x in raw]) for k in raw[0] if k!='phase'}
    assert all(np.isfinite(x).all() for x in a.values())
    assert v['settings']==dict(json.loads((R/'release/level.json').read_text())['settings'],hold=30000,bouts=[6],name='T02_flat_30s')
    assert all(x['phase']=='Stand' for x in raw[:6000])
    stance=slice(40,6000)
    assert max(a['tilt_deg'][stance])<5 and min(a['left_N'][stance])>1 and min(a['right_N'][stance])>1
    rows=[]
    for leg,group in itertools.groupby(range(len(raw)),lambda i:int(a['swing'][i])):
        if leg<0:continue
        ids=list(group)
        foot=['left','right'][leg];other=['right','left'][leg]
        assert leg==len(rows)%2
        # Corresponds to the controller's 5 ms observation window, including the last swing sample.
        force=a[foot+'_N'][ids];support=a[other+'_N'][ids];low=a[foot+'_low_mm'][ids]
        good=(support>5)&(force<.5)&(low>3)
        count=max((len(list(g)) for ok,g in itertools.groupby(good) if ok),default=0)
        q=ids[0]-1;z=ids[-1]
        dx=a[foot+'_x_mm'][z]-a[foot+'_x_mm'][q]
        slip=max(np.hypot(*[a[other+'_'+k+'_mm'][ids]-a[other+'_'+k+'_mm'][q] for k in 'xy']))
        ref=v['steps'][len(rows)]
        assert count*5==ref['air_ms'] and round(dx,3)==ref['advance_mm'] and round(slip,3)==ref['slip_mm']
        assert count*5>=100 and dx>10 and slip<=3 and force[-1]>1
        rows.append(dict(step=len(rows)+1,leg=foot,first_ms=int(a['tick_ms'][ids[0]]),last_ms=int(a['tick_ms'][z]),
                   simultaneous_ms=count*5,peak_clearance_mm=round(max(low),5),advance_mm=round(dx,5),
                   support_drift_mm=round(slip,5),landing_N=round(force[-1],5)))
    assert len(rows)==v['valid']==6 and v['stood'] and v['invalid']==0 and v['tilt_deg']<10 and not v['fault']
    drift=[float(np.ptp(a[k+'_mm'][-200:])) for k in 'xy']
    assert max(drift)<1 and min(a['left_N'][-200:])>1 and min(a['right_N'][-200:])>1
    assert v['pass'] and not v['collision'] and not v['limit_ms'] and v['stops'][0]['ok']
    out('T02-steps.csv',rows)
    print('T02 numeric screen passed',len(rows),min(r['simultaneous_ms'] for r in rows),'ms',drift)
    return v
def build():
    t=t02()
    runs={}
    for f,n in [('comparison',100),('retest',8),('holdout',16)]:
        rows=read(R/(f+'.csv'))
        assert len(rows)==n
        for row in rows:
            k=row['case'];r=json.loads((R/'release'/(k+'.json')).read_text())
            assert k not in runs and k==r['settings']['name'] and r['w13_derating']['loss']==0
            assert r['settings'].get('hold',1000)==1000 and r['pass']
            runs[k]=r
    assert len(runs)==124
    loss=read(R/'loss.csv')
    assert len(loss)==10 and sum(x['passed']=='True' for x in loss)==9
    old=read(R/'envelope.csv')
    targets={r['axis']:r for r in read(R/'targets.csv')}
    env=[];bench=[];flags=[]
    for i,row in enumerate(old):
        j=row['joint']
        v={'joint':j,'model':row['model']}
        for k,d in [('torque','peak_Nm'),('rms','rms_Nm'),('max_rad_s','speed_rad_s'),('margin_pct','reserve_pct')]:
            fn=min if k=='margin_pct' else max
            val,name=fn((x[k][i],n) for n,x in runs.items())
            assert fn(x[k][i] for x in list(runs.values())[:100])==float(row[d])
            v[d]=val; v[d+'_case']=name
            if k!='margin_pct':assert t[k][i]<=val,(k,j)
        env.append(v)
        for n,r in runs.items():
            if r['margin_pct'][i]<5:
                flags.append(dict(axis=j,case_id=n,minimum_pct=r['margin_pct'][i],walk_pass=r['pass'],
                             scope='W15 holdout vs lateral screen' if i in [6,7,12] and r['settings'].get('pulse',[0]*5)[4] else 'advisory only'))
        if j in targets:
            oldrow=targets[j]
            bench.append(dict(axis=j,model=v['model'],peak_Nm=v['peak_Nm'],peak_with_5pct_Nm=v['peak_Nm']/.95,
                              rms_Nm=v['rms_Nm'],speed_rad_s=v['speed_rad_s'],bins=math.ceil(v['speed_rad_s']),
                              previous_peak_Nm=oldrow['peak_Nm'],previous_rms_Nm=oldrow['rms_Nm'],
                              previous_speed_rad_s=oldrow['speed_rad_s'],previous_bins=oldrow['bins']))
    assert len(env)==15 and len(bench)==5
    out('axes-124.csv',env);out('bench-targets.csv',bench);out('below-5pct.csv',flags)
    print('Axis-case flags',len(flags),[(x['axis'],x['case_id']) for x in flags])
    for name,k,n in [('case','status',30),('disc','status',29)]:
        rows=read(EXP/'W13/results'/(name+'_review.csv'))
        assert len(rows)==n and all(r[k]=='MISSING' for r in rows)
    print('No confirmed house or disc interface checks.')
if __name__=='__main__':
    if not __debug__:raise RuntimeError('Assertions required')
    build()

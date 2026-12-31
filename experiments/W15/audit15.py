"""Rebuild the W15 summary from archived raw outputs and W14. Assertions required."""
from run15 import *
from check13 import envelope
from bench14 import read,save
import bench15
from collections import Counter
DIR=OUT/'release'
OPTIONS=json.loads((HERE/'release.json').read_text())
def check(n,v):
    a=baseline(n)
    c=a['settings']
    if n in NEW:c.update(name=n,rep=int(n.rsplit('_',1)[1]))
    assert v['settings']==dict(c,balance=dict(c['balance'],**OPTIONS)),n
    assert v['kg']==a['kg'] and v['w13_derating']['loss']==0
    assert v['axis_ms']==v['axis_limit_ms'] and len(v['axis_ms'])==15
    if not v['edits'] and n not in NEW:
        for k in a:
            if k not in ('settings','policy_sha256'):assert a[k]==v[k],(n,k)
    if n not in NEW:
        assert a.get('start_ms')==v.get('start_ms')
        for k,x in a.get('deviations',{}).items():
            if k!='gyro_error_rad_s':assert x==v['deviations'][k],(n,k)
    if n in cases()+EXTRAS:assert v['pass'],n
    if v['pass']:
        assert v['clean'] and v['stood'] and v['walk_ok'] and not v['fault'] and not v['collision']
        assert v['limit_ms']==v['invalid']==sum(v['axis_ms'])==0
        assert v['tilt_deg']<10 and v['slip_mm']<=3 and min(v['margin_pct'])>0
        assert v['valid']==len(v['steps'])==sum(c['bouts'])
        assert all(s['ok'] and s['leg']=='LR'[j%2] and s['air_ms']>=100 and s['advance_mm']>=10 for j,s in enumerate(v['steps']))
        assert len(v['stops'])==len(c['bouts']) and all(s['ok'] and s['drift_mm']<1 for s in v['stops'])
        if 'pulse' in c:assert v['force_ms']==80 and v['recovery_ms']<=2500 and v['valid']-c['pulse'][1]>=3
        if c.get('lane'):assert abs(v['y_mm'])<=10 and abs(v['yaw_deg'])<=1 and v['peak_yaw_deg']<=5 and v['max_mid_mm']<=15
        if 'past_mm' in v:assert v['past_mm']>0 and v['ridge_contact']
    row=dict(case=n,side=bool(c.get('pulse',[0]*5)[4]),passed=v['pass'],edits=v['edits'],steps=v['valid'],slip_mm=v['slip_mm'],tilt_deg=v['tilt_deg'],limit_ms=v['limit_ms'],recovery_ms=v.get('recovery_ms',''),air_ms=min(s['air_ms'] for s in v['steps']))
    for version,r in [('W14',a if n not in NEW else None),('W15',v)]:
        if not r:continue
        i=np.argmin(r['margin_pct'])
        row[version+'_axis']=AXES[i]
        row[version+'_min_pct']=r['margin_pct'][i]
        for j in range(15):row[version+'_'+AXES[j]+'_pct']=r['margin_pct'][j]
    return row
def table(name,rows):
    rows=list(rows)
    path=OUT/(name+'.csv')
    if '--export' in sys.argv:save(path,rows)
    assert read(path)==[{k:str(v) for k,v in r.items()} for r in rows],name
def windows():
    for n,i in [(HIP,6),(ROLL,5),(ANKLE,8),(base.K,7),(base.S,12)]:
        v=record(n,DIR)
        with np.load(DIR/(n+'.npz')) as archive:
            f=dict(archive)
            origin=v.get('start_ms',v['peak_ms'][i])
            assert np.array_equal(f['tick'],origin+np.arange(-200,1501))
            peak=np.abs(f['torque'][:,i])
            assert abs(max(peak)-v['torque'][i])<1e-6
            assert f['tick'][np.argmax(peak)]==v['peak_ms'][i]
            rows=[dict(case=n,axis=AXES[i],tick_ms=t,offset_ms=t-origin,phase=f['phase'][k],joint_rad=f['q'][k,7+i],speed_rad_s=f['speed'][k,i],delivered_target_rad=f['command'][k,i],output_Nm=f['torque'][k,i],directional_limit_Nm=f['limit'][k,i],left_N=f['sensors'][k,0],right_N=f['sensors'][k,1]) for k,t in enumerate(f['tick'])]
            table(AXES[i],rows)
def stats(label,rows):
    print(label,len(rows),'passed',sum(x['passed'] for x in rows),'steps',sum(x['steps'] for x in rows),'edited',sum(x['edits']>0 for x in rows),'peak tilt',max(x['tilt_deg'] for x in rows),'max slip',max(x['slip_mm'] for x in rows))
    for j in [5,6,7,12]:
        print(AXES[j],*[min((round(x[p+'_'+AXES[j]+'_pct'],4),x['case']) for x in rows) for p in ('W14','W15') if p+'_axis' in rows[0]])
def losses():
    for n in [base.K,base.S]:
        for x in [.05,.075,.1,.15,.2]:
            r=record(n+'_'+str(x),DIR)
            assert r['w13_derating']==dict(axes=['R_knee','R_shoulder'],loss=x)
            assert r['settings']==record(n,DIR)['settings']
            yield dict(case=n,cut_pct=x*100,passed=r['pass'],valid=r['valid'],limit_ms=r['limit_ms'],knee_ms=r['axis_ms'][7],shoulder_ms=r['axis_ms'][12],knee_pct=r['margin_pct'][7],shoulder_pct=r['margin_pct'][12])
def main():
    if not __debug__:raise RuntimeError('Enable assertions.')
    assert len(set(cases()))==100 and len(set(EXTRAS))==8 and len(set(NEW))==16
    assert not {int(n.split('_')[-1]) for n in NEW}&{baseline(n)['settings'].get('rep') for n in cases()+EXTRAS}
    for label,group in [('comparison',cases()),('retest',EXTRAS),('holdout',NEW)]:
        names=[n for n in group if (DIR/(n+'.json')).exists()]
        if '--partial' not in sys.argv:assert len(names)==len(group)
        if not names:continue
        data={n:record(n,DIR) for n in names}
        rows=[check(n,r) for n,r in data.items()]
        stats(label,rows)
        if label=='comparison':
            side=[x for x in rows if x['side']]
            stats('lateral',side)
            if len(names)==100 and '--partial' not in sys.argv:
                assert len(side)==69 and sum(r['steps'] for r in rows)==1228
                assert all(min(v['margin_pct'][i] for i in (6,7,12))>=5 for n,v in data.items() if v['settings'].get('pulse',[0]*5)[4])
                env=list(envelope(data))
                table('envelope',env)
                summary,_=bench15.evaluate(read(HERE/'bench_input.csv'),env)
                assert all(x['decision']=='MISSING' for x in summary)
                table('bench_status',summary)
                table('targets',[dict(axis=x['joint'],peak_Nm=x['peak_Nm'],minimum_capacity_Nm=float(x['peak_Nm'])/.95,
                     rms_Nm=x['rms_Nm'],speed_rad_s=x['speed_rad_s'],bins=bench15.LIMITS[x['joint']]) for x in env if x['joint'] in bench15.MODELS])
        if '--partial' not in sys.argv:table(label,rows)
    if '--partial' in sys.argv:return
    k='test_stress_390_3_R_1237'
    assert all(v==record(k,DIR)[key] for key,v in record('W14_'+k,OUT).items() if key!='settings')
    windows()
    table('loss',losses())
    print('Verified main, retest, holdout, late control, deratings and five windows.')
if __name__=='__main__':main()

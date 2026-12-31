"""Validate all results and emit human-readable tables without changing any baseline."""
from final14 import *
from assess13 import read
from check13 import envelope
from bench14 import score
from functools import lru_cache

def acceptance(n,a,r):
    c=r['settings']
    assert c['name']==n and c==dict(a['settings'],balance=dict(a['settings']['balance'],**configured())),n
    assert a['kg']==r['kg'] and abs(r['kg']-2.76907493)<1e-7
    assert r['pass'] and r['stood'] and r['walk_ok'] and r['clean'] and not r['fault'] and not r['collision'],n
    assert r['w13_derating']['loss']==0 and r['axis_ms']==r['axis_limit_ms']==[0]*15
    assert r['tilt_deg']<10 and r['slip_mm']<=3 and r['limit_ms']==r['invalid']==0
    assert len(r['margin_pct'])==len(r['margin_Nm'])==15
    assert min(r['margin_Nm'])>1e-6 and all(0<x<=100 for x in r['margin_pct'])
    assert all(0<i<=r['time_ms'] for i in r['peak_ms'])
    assert r['valid']==len(r['steps'])==sum(c['bouts'])
    assert all(s['ok'] and s['leg']=='LR'[i%2] and s['air_ms']>=100 and s['advance_mm']>=10
               for i,s in enumerate(r['steps']))
    assert len(r['stops'])==len(c['bouts']) and all(s['ok'] and s['drift_mm']<1 for s in r['stops'])
    if c.get('lane'):
        assert abs(r['y_mm'])<=10 and abs(r['yaw_deg'])<=1 and r['peak_yaw_deg']<=5 and r['max_mid_mm']<=15
    if 'pulse' in c:assert r['force_ms']==80 and r['recovery_ms']<=2500 and r['valid']-c['pulse'][1]>=3
    if 'past_mm' in r:assert r['past_mm']>0 and r['ridge_contact']
    if not early(n):assert not r["early_catches"] and all(r[k]==v for k,v in a.items() if k!="settings")
    else:assert r['early_catches'] and r['catches'][0]==a['catches'][0]
    # The final gyro random walk depends on the number of samples up to the stop.
    for key,v in a.get('deviations',{}).items():
        if key!='gyro_error_rad_s':assert v==r['deviations'][key],(n,key)
    assert r['responses']==a['responses']
    assert r.get('start_ms')==a.get('start_ms')
    if 'pulse' in c and c['pulse'][4]!=0:assert min(r['margin_pct'][i] for i in KIN)>=5,(n,r['margin_pct'])
    out=dict(case=n,group=c['group'],side_push=bool('pulse' in c and c['pulse'][4]!=0),
        early_catch=bool(r['early_catches']),steps=r['valid'],x_mm=r['x_mm'],y_mm=r['y_mm'],
        peak_yaw_deg=r['peak_yaw_deg'],limit_ms=r['limit_ms'],passed=r['pass'])
    for ver,x in [('W13',a),('W14',r)]:
        i=int(np.argmin(x['margin_pct']))
        out[ver+'_tightest']=AXES[i]
        out[ver+'_min_pct']=x['margin_pct'][i]
        for key in ('tilt_deg','slip_mm','recovery_ms'):out[ver+'_'+key]=x.get(key,'')
        for j in KIN:
            for k in ('torque','rms','margin_Nm','margin_pct'):
                out[ver+'_'+AXES[j]+'_'+k]=x[k][j]
    return out

def analyse(names):
    values={n:record(n,T) for n in names}
    rows=[acceptance(n,record(n),v) for n,v in values.items()]
    lat=[r for r in rows if r['side_push']]
    active=[r for r in rows if r['early_catch']]
    print('total',len(rows),'steps',sum(r['steps'] for r in rows),'lateral',len(lat),'early',len(active))
    for label,part in [('side',lat),('all',rows),('changed',active)]:
        if not part:continue
        for f in ('min_pct','R_knee_margin_pct','R_shoulder_margin_pct','tilt_deg','slip_mm','recovery_ms'):
            fn=min if 'pct' in f else max
            print(label,f,*[fn((r[rev+'_'+f],r['case']) for r in part if r[rev+'_'+f]!='') for rev in ('W13','W14')])
    return rows,values
def losses():
    out=[]
    for n in (K,S):
        for amt in [.05,.075,.10,.15,.20]:
            r=record(n+'_'+str(amt),STRESS)
            assert r['settings']==record(n,T)['settings']
            assert r['w13_derating']==dict(axes=['R_knee','R_shoulder'],loss=amt)
            assert r['axis_limit_ms']==r['axis_ms']
            if r['pass']:assert not r['limit_ms'] and r['valid']==6
            out.append(dict(case=n,cut_pct=round(100*amt,3),passed=r['pass'],steps=r['valid'],
                fault=r['fault'],limit_ms=r['limit_ms'],knee_limit_ms=r['axis_ms'][7],
                shoulder_limit_ms=r['axis_ms'][12],knee_pct=r['margin_pct'][7],
                shoulder_pct=r['margin_pct'][12],tilt_deg=r['tilt_deg'],slip_mm=r['slip_mm']))
    return out

def validate_traces():
    for n,i in [(K,7),(S,12)]:
        window=read(R/(AXES[i]+'_window.csv'))
        assert len(window)==1701
        assert [int(row['from_push_ms']) for row in window]==list(range(-200,1501))
        for ver,folder in [('W13',prior.T),('W14',T)]:
            r=record(n,folder)
            with np.load(R/'traces'/(ver+'_'+n+'.npz')) as f:
                u=abs(f['torque'])
                assert len(u)==r['time_ms'] and u.shape[1]==15
                assert np.allclose(u.max(axis=0),r['torque'],atol=1e-6,rtol=0)
                assert np.allclose(np.sqrt((u*u).mean(axis=0)),r['rms'],atol=1e-6,rtol=0)
                assert np.allclose((100*(1-u/f['limit'])).min(axis=0),r['margin_pct'])
                if ver=='W14':
                    assert np.array_equal(u.argmax(axis=0)+1,r['peak_ms'])
                    for row in window:
                        j=int(row['tick_ms'])-1
                        assert j+1==r['start_ms']+int(row['from_push_ms'])
                        assert float(row['output_Nm'])==float(f['torque'][j,i])
def main():
    names=cases()
    if '--partial' in sys.argv:
        analyse([n for n in names if (T/(n+'.json')).exists()])
        return
    assert len(names)==len(set(names))==100
    assert set(names)=={p.stem for p in T.glob('*.json')}
    rows,data=analyse(names)
    assert sum(r['early_catch'] for r in rows)==27
    assert sum(r['steps'] for r in rows)==1228
    validate_traces()
    env=list(envelope(data))
    target=[]
    for i in KIN:
        row=env[i]
        target.append(dict(joint=AXES[i],model=row['model'],max_Nm=row['peak_Nm'],
            force_at_50mm_N=round(row['peak_Nm']/.05,4),min_supported_Nm_5pct=round(row['peak_Nm']/.95,6),
            min_force_50mm_N_5pct=round(row['peak_Nm']/.95/.05,4),
            rms_Nm=row['rms_Nm'],speed_rad_s=row['speed_rad_s']))
    missing=list(score(read(ROOT/'bench_input.csv'),env))
    assert all(x['decision']=='MISSING' for x in missing)
    for key,items in [('comparison',rows),('envelope',env),('targets',target),('loss',losses()),('bench_status',missing)]:
        f=R/(key+'.csv')
        if '--export' in sys.argv:save(f,items)
        assert read(f)==[{k:str(v) for k,v in r.items()} for r in items]
    print('Validated 100 regressions, 10 deratings and four paired motion traces.')
if __name__=='__main__':main()

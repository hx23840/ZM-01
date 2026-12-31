"""Audit all frozen runs. Export only after checking each full simulation."""
from verify13 import C, R, T, AXES, OPTIONS, cases, json, np, mj, sys
from fit13 import ROOT, save, inventory, retainers, check
from assess13 import blank, review, read

def record(p,n):
    return json.loads((p/(n+'.json')).read_text())

def evaluate_row(n,r,old):
    c=r['settings']
    assert c==dict(old['settings'],balance={**old['settings']['balance'],**OPTIONS}),n
    assert r['kg']==old['kg'] and abs(r['kg']-2.76907493)<1e-7
    assert r['pass'] and r['stood'] and not r['fault'] and not r['collision'],n
    assert r['clean'] and r['walk_ok'] and not r['invalid']
    assert r['tilt_deg']<10 and r['slip_mm']<=3 and r['limit_ms']==0
    assert r['axis_limit_ms']==r['axis_ms']==[0]*15
    assert len(r['margin_pct'])==len(r['margin_Nm'])==15
    assert all(0<x<=100 for x in r['margin_pct']) and min(r['margin_Nm'])>1e-6
    assert r['valid']==len(r['steps'])==sum(c['bouts'])
    assert all(s['ok'] and s['leg']=='LR'[i%2] and s['air_ms']>=100 and s['advance_mm']>=10
               for i,s in enumerate(r['steps']))
    assert len(r['stops'])==len(c['bouts']) and all(s['ok'] and s['drift_mm']<1 for s in r['stops'])
    if c.get('lane'):
        assert abs(r['y_mm'])<=10 and abs(r['yaw_deg'])<=1 and r['peak_yaw_deg']<=5 and r['max_mid_mm']<=15
    if 'pulse' in c:assert r['force_ms']==80 and r['recovery_ms']<=2500 and r['valid']-c['pulse'][1]>=3
    if 'past_mm' in r:assert r['past_mm']>0 and r['ridge_contact']
    if not r['responses']:
        assert not r['active_targets']
        assert all(r[k]==v for k,v in old.items() if k!='settings'),n
    else:
        assert r['active_targets']
        assert r['responses'][0][0]==r['active_targets'][0][0]
    assert r['w13_derating']['loss']==0
    h=record(R/'high',n)
    u=record(R/'final',n)
    j=int(np.argmin(r['margin_pct']))
    row=dict(case=n,group=c['group'],W12=old['pass'],taller=h['pass'],early=u['pass'],W13=r['pass'],
             triggered=len(r['responses']),steps=r['valid'],x_mm=r['x_mm'],y_mm=r['y_mm'],
             slip_before_mm=old['slip_mm'],slip_mm=r['slip_mm'],tilt_deg=r['tilt_deg'],
             peak_yaw_deg=r['peak_yaw_deg'],limit_ms=r['limit_ms'],recovery_ms=r.get('recovery_ms',''),
             tightest=AXES[j],margin_pct=r['margin_pct'][j],margin_Nm=r['margin_Nm'][j])
    for i in [2,7]:
        side=AXES[i][0]
        row[side+'_before_Nm']=old['torque'][i]
        row[side+'_peak_Nm']=r['torque'][i]
        row[side+'_rms_Nm']=r['rms'][i]
        row[side+'_margin_pct']=r['margin_pct'][i]
    return row

def envelope(records):
    for i,axis in enumerate(AXES):
        row=dict(joint=axis,model='ST-3250-C001' if i<10 else 'ST-3215-C018')
        for f,label in [('torque','peak_Nm'),('rms','rms_Nm'),('max_rad_s','speed_rad_s'),
                        ('margin_Nm','reserve_Nm'),('margin_pct','reserve_pct')]:
            name=(min if f.startswith('margin') else max)(records,key=lambda n:records[n][f][i])
            row[label]=records[name][f][i]
            row[label+'_case']=name
        yield row

def sweep(records):
    files=sorted((R/'derate').glob('*.json'))
    assert len(files)==21
    trials=[]
    for p in files:
        a=json.loads(p.read_text())
        name=a['settings']['name']
        assert a['settings']==records[name]['settings']
        scale=a['w13_derating']
        j=7 if name=='force_Swing_2_B' else 2
        assert a['axis_ms']==a['axis_limit_ms']
        assert a['pass']==(scale['loss']<(.07 if j==7 else .1))
        assert a['pass']==(not a['limit_ms'])
        trials.append(dict(case=name,axes='+'.join(scale['axes']),loss_pct=round(scale['loss']*100,2),
            knee=AXES[j],peak_Nm=a['torque'][j],knee_limit_ms=a['axis_ms'][j],limit_ms=a['limit_ms'],
            valid=a['valid'],slip_mm=a['slip_mm'],recovery_ms=a['recovery_ms'],passed=a['pass']))
    assert len({(r['case'],r['axes'],r['loss_pct']) for r in trials})==21
    return trials

def compare(p,rows):
    assert [{k:str(v) for k,v in row.items()} for row in rows]==read(p),p

def main():
    model=mj.MjModel.from_xml_path(str(ROOT.parent/'W12/model/flat.xml'))
    assert model.nu==15 and model.nq==22 and model.opt.timestep==.001
    assert abs(model.body_mass.sum()-2.76907493)<1e-7
    names=cases()
    assert len(names)==len(set(names))==100
    assert set(names)=={p.stem for p in T.glob('*.json')}
    data={n:record(T,n) for n in names}
    rows=[evaluate_row(n,r,record(C,n)) for n,r in data.items()]
    assert sum(r['taller'] for r in rows)==88 and sum(r['early'] for r in rows)==98
    triggers=[r['case'] for r in rows if r['triggered']]
    print('Response cases',triggers)
    env=list(envelope(data))
    loss=sweep(data)
    loads=read(R/'loads.csv')
    assert len({(v['version'],v['case'],v['joint']) for v in loads})==len(loads)==120
    for v in loads:
        n=v['case']
        i=AXES.index(v['joint'])
        r=data[n] if v['version']=='W13' else record(C,n)
        assert abs(float(v['peak_Nm'])-r['torque'][i])<1e-6
        assert abs(float(v['rms_Nm'])-r['rms'][i])<1e-6
        if v['version']=='W13':assert abs(float(v['min_margin_pct'])-r['margin_pct'][i])<1e-8
    for rev,n in set((v['version'],v['case']) for v in loads):
        with np.load(R/'traces'/(rev+'_'+n+'.npz')) as a:
            assert np.array_equal(a['ms'],np.arange(-200,951))
            assert a['q'].shape==(1151,22) and a['Nm'].shape==(1151,15)
            assert np.all(abs(a['Nm'])<a['bound'])
    compare(ROOT/'model/case_fasteners.csv',inventory())
    compare(ROOT/'model/retainers.csv',retainers())
    assert all(x['status']=='MISSING' for x in check(read(ROOT/'inspection.csv')))
    if '--export' in sys.argv:
        save(R/'comparison.csv',rows)
        save(R/'envelope.csv',env)
        save(R/'loss.csv',loss)
        if not (ROOT/'bench.csv').exists():save(ROOT/'bench.csv',blank(env))
    for p,x in [('comparison',rows),('envelope',env),('loss',loss)]:compare(R/(p+'.csv'),x)
    assert all(r['status']=='MISSING' for r in review(env,read(ROOT/'bench.csv')))
    print('100/100,',sum(r['steps'] for r in rows),'valid steps across resets. Tightest',min(rows,key=lambda r:r['margin_pct']))
    print('21 deratings checked. No measured hardware evidence.')
if __name__=='__main__':main()

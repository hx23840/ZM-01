"""Unchanged W11 settings for extended regression on the new mass properties."""
from replay12 import (ROOT, RECORDS, OUT, REVISED, CASES, write_csv, evaluate, json,
                      ProcessPoolExecutor, csv)

def compare(row):
    name=row['name']
    a=json.loads((RECORDS/(name+'.json')).read_text())
    path=OUT/(name+'.json')
    if name in CASES:
        b=json.loads(path.read_text())
    else:
        b=evaluate(a['settings'],False)
        path.write_text(json.dumps(b,indent=1,allow_nan=False)+'\n')
    assert a['settings']==b['settings'] and abs(b['kg']-2.76907493)<1e-7
    fields=('pass','valid','slip_mm','tilt_deg','limit_ms','peak_Nm','yaw_deg','peak_yaw_deg','y_mm','recovery_ms')
    return dict(name=name,group=row['group'],**{key+'_'+rev:r.get(key) for key in fields for rev,r in [('A',a),('B',b)]})

if __name__=='__main__':
    if not REVISED:raise SystemExit('use --revised')
    rows=list(csv.DictReader((RECORDS/'summary.csv').open()))
    selected=[r for r in rows if r['group'] in ('surface','holdout','lane','stress','boundary','extra','aligned')
              or (r['group']=='limit' and r['name'].endswith('5')) or r['name'] in CASES]
    print('selected',len(selected),flush=True)
    with ProcessPoolExecutor(5) as pool:
        table=list(pool.map(compare,selected))
    write_csv('comparison.csv',table)
    print('failures',[r['name'] for r in table if not r['pass_B']])

"""Candidate C. Identical W12 robot, change maximum per-foot yaw correction only."""
from replay12 import OUT, REVISED, evaluate, ProcessPoolExecutor, json, csv

TARGET=OUT.parent/'limited'

def test(row):
    name=row['name']
    old=json.loads((OUT/(name+'.json')).read_text())
    settings=old['settings']
    assert 'cap' not in settings.get('balance',{})
    settings.setdefault('balance',{})['cap']=2.0
    new=evaluate(settings,False)
    (TARGET/(name+'.json')).write_text(json.dumps(new,indent=1,allow_nan=False)+'\n')
    return {**row,**{k[:-1]+'C':new.get(k[:-2]) for k in row if k.endswith('_B')}}

if __name__=='__main__':
    if not REVISED:raise SystemExit('use --revised')
    rows=list(csv.DictReader((OUT/'comparison.csv').open()))
    with ProcessPoolExecutor(5) as pool:table=list(pool.map(test,rows))
    with (TARGET/'comparison.csv').open('w',newline='') as f:
        w=csv.DictWriter(f,list(table[0]))
        w.writeheader()
        w.writerows(table)
    print('failed',[r['name'] for r in table if not r['pass_C']])

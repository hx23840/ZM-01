"""Re-evaluate C where A/B data cannot be reused. Check every reuse against full logs."""
from replay12 import (LIMITED, ROOT, OUT, CASES, run, write_csv, json, csv, np,
                      ProcessPoolExecutor, sys)
from harness import load_lib, build, inspect

BASE=ROOT/'results/revised'

def read(path):return list(csv.DictReader(path.open()))

def equivalent(name):
    expected=json.loads((BASE/(name+'.json')).read_text())
    actual=json.loads((OUT/(name+'.json')).read_text())
    if max(abs(e['turn']) for e in expected['history'])>2:return False
    expected['settings'].setdefault('balance',{})['cap']=2.
    assert expected==actual
    return True

if __name__=='__main__':
    if not LIMITED:raise SystemExit('use --revised --limited')
    changed=[k for k in CASES if not equivalent(k)]
    if '--loads' in sys.argv:
        with ProcessPoolExecutor(3) as pool:data=list(pool.map(run,changed))
        for key,i in [('runs',0),('loads',1)]:
            table=[dict(r,exact_W11=False) if i==0 else r for r in read(BASE/(key+'.csv')) if r['case'] not in changed]
            for result in data:table.extend([result[0]] if i==0 else result[1])
            write_csv(key+'.csv',table)
    else:
        lib=load_lib(sys.argv[1])
        trees,keys=build(lib)
        table=[r for r in read(BASE/'harness.csv') if r['case'] not in changed]
        try:
            for name in changed:table.extend(inspect(name,lib,trees,keys))
            write_csv('harness.csv',table)
        finally:
            for t in trees.values():lib.release(t)

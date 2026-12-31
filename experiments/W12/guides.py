"""Screen a 4 mm perpendicular lead out of both M4 and M2 connectors."""
from harness import build, inspect, load_lib, guided
from replay12 import LIMITED, OUT, ROOT, REVISED, CASES, sys, write_csv, json
if __name__=='__main__':
    assert REVISED
    lib=load_lib(sys.argv[1])
    trees,keys=build(lib)
    (ROOT/'model/routes.json').write_text(json.dumps(guided(),indent=1))
    try:
        names=CASES
        prior=[]
        if LIMITED:
            from verify_motion import BASE, read, equivalent
            names=[name for name in CASES if not equivalent(name)]
            prior=[r for r in read(BASE/'guided.csv') if r['case'] not in names]
        write_csv('guided.csv',prior+[row for name in names for row in inspect(name,lib,trees,keys,True)])
    finally:
        for tree in trees.values():lib.release(tree)

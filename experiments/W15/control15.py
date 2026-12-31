"""Independent comparison on the late-push holdout using the original W14 class."""
from run15 import *
def control(n):
    assert n in NEW
    orig=run14.trial
    def inject(name,params,loss,indices):
        c=baseline(name)['settings']
        c.update(name=name,rep=int(name.rsplit('_',1)[1]))
        with contextlib.redirect_stdout(io.StringIO()):
            r=base.platform_test.evaluate(c,False)
        r['w13_derating']=dict(loss=loss,axes=[AXES[i] for i in indices])
        return r
    run14.trial=inject
    try:r=base.simulate(n,base.configured())
    finally:run14.trial=orig
    new=record(n,OUT/'release')
    assert new['edits']==0 and all(v==new[k] for k,v in r.items() if k!='settings')
    print(n,r['margin_pct'][7],'unchanged',flush=True)
    (OUT/('W14_'+n+'.json')).write_text(json.dumps(r,indent=1,allow_nan=False)+'\n')
if __name__=='__main__':control('test_stress_390_3_R_1237')

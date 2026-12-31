"""Audit tuning history and separate regression from the additional draws."""
from final14 import cases, R, T, ROOT, record, save, prior, json, early
from hashlib import sha256
from bench14 import read
import sys
def table(name,rows):
    path=R/(name+'.csv')
    if '--export' in sys.argv:save(path,rows)
    assert read(path)==[{k:str(v) for k,v in r.items()} for r in rows]
def main():
    baseline={n:record(n) for n in cases()}
    stages=[]
    for tag,d,policy in [('W13',prior.T,None),('A',R/'verified','policy.json'),('B',R/'final','final.json'),('C',T,'release.json')]:
        assert {f.stem for f in d.glob('*.json')}==set(baseline)
        side=[]
        scores=[]
        for n,a in baseline.items():
            r=record(n,d)
            cfg=a['settings'].copy()
            if policy and (tag!='A' or early(n)):
                cfg['balance']=dict(cfg['balance'],**json.loads((ROOT/policy).read_text()))
            assert r['settings']==cfg and r['kg']==a['kg'] and r['pass'] and not r['limit_ms'],(n,tag)
            scores.append(r)
            if cfg.get('pulse',[0]*5)[4]:side.append(r)
        assert len(side)==69
        out=dict(stage=tag,run_count=len(scores),valid_steps=sum(r['valid'] for r in scores),side_count=len(side))
        for i,key in [(7,'knee'),(12,'shoulder'),(6,'hip_pitch')]:
            v=min(side,key=lambda x:x['margin_pct'][i])
            out[key+'_pct']=v['margin_pct'][i]
            out[key+'_case']=v['settings']['name']
        stages.append(out)
    table('stages',stages)
    extra=[]
    for f in sorted((R/'retest').glob('*.json')):
        a,b=[record(f.stem,R/x) for x in ['unseen','retest']]
        for r,p in [(a,'final.json'),(b,'release.json')]:
            assert r['policy_sha256']==sha256((ROOT/p).read_bytes()).hexdigest()
        assert dict(a['settings'],balance=b['settings']['balance'])==b['settings']
        assert b['pass'] and not b['limit_ms'] and b['valid']==6 and min(b['margin_pct'][j] for j in [7,12])>=5
        j=a['settings']['pulse'][1]
        o=dict(case=f.stem)
        for ver,x in [('B',a),('C',b)]:
            o[ver+'_pass']=x['pass']
            for k in ['air_ms','clearance_mm']:o[ver+'_'+k]=x['steps'][j][k]
        extra.append(o)
    assert len(extra)==8 and [r['case'] for r in extra if not r['B_pass']]==['new_stress_150_3_R_809']
    table('extra_comparison',extra)
    print('Four revisions and eight extra pairs checked.')
if __name__=='__main__':main()

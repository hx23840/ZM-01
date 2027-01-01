"""Offline W15 input audit. A bin index labels a covered interval, not an instruction to drive a motor."""
from audit import HERE,W,read,out,sys,math,R
sys.path.insert(0,str(W))
import bench15
from pathlib import Path
from contextlib import contextmanager
@contextmanager
def expanded():
    # Keep the five-axis qualification schema and add only the missing speed interval.
    old=bench15.LIMITS
    try:
        bench15.LIMITS={r['axis']:int(r['bins']) for r in read(HERE/'bench-targets.csv')}
        yield
    finally:bench15.LIMITS=old
def intervals():
    for r in read(HERE/'bench-targets.csv'):
        for j in range(1,int(r['bins'])+1):
            yield dict(axis=r['axis'],speed_high_rad_s=j,lower_rad_s=j-1,lower_closed=j==1,
                       through_rad_s=min(j,float(r['speed_rad_s'])),directions='both',torque_signs='+ and -')
def evaluate(path,case=None):
    rows=bench15.bench14.read(path)
    with expanded():
        key=bench15.bench14.key
        missing=set(map(key,bench15.blank()))-set(map(key,rows))
        if missing:raise ValueError('Missing speed / torque coverage: '+str(sorted(missing)))
        env=read(HERE/'axes-124.csv')
        summary,curve=bench15.evaluate(rows,env)
        if case:
            if case not in bench15.cases()+bench15.EXTRAS+bench15.NEW:raise ValueError('Unknown run')
            limits={x['joint']:float(x['speed_rad_s']) for x in env}
            prior=bench15.clip
            def guard(s,curves):
                for j in bench15.MODELS:
                    if abs(s.data.qvel[6+bench15.AXES.index(j)])>limits[j]+.000005:
                        raise ValueError('Replay exceeds sampled demand range for '+j)
                prior(s,curves)
            bench15.clip=guard
            try:print(bench15.apply(case,rows,env))
            finally:bench15.clip=prior
        return summary
if __name__=='__main__':
    if sys.argv[1:]==['--template']:
        # Never overwrite an existing evidence file.
        with expanded():
            if not (HERE/'input-26.csv').exists():out('input-26.csv',bench15.blank())
        out('intervals.csv',list(intervals()))
    else:
        rows=evaluate(Path(sys.argv[1]),sys.argv[2] if len(sys.argv)>2 else None)
        for r in rows:print(r['joint'],r['decision'])

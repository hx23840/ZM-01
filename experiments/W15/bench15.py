"""Use W14 data checks with a five-axis W15 envelope. Single-process offline use only."""
from run15 import *
from contextlib import contextmanager
import bench14,trace14,peaks15
import math,csv
LIMITS={'R_hip_roll':1,'R_hip_pitch':3,'R_knee':3,'R_ankle_pitch':3,'R_shoulder':2}
MODELS={axis:('ST-3215-C018' if axis=='R_shoulder' else 'ST-3250-C001') for axis in LIMITS}
@contextmanager
def schema():
    prev=bench14.AX,bench14.LIMITS
    bench14.AX,bench14.LIMITS=MODELS,LIMITS
    try:yield
    finally:bench14.AX,bench14.LIMITS=prev
def blank():
    with schema():return list(bench14.template())
def evaluate(rows,env):
    with schema():
        evidence=bench14.parse(rows)
        out=list(bench14.score(rows,env))
    return out,evidence
def clip(s,curve):
    for j in MODELS:
        i=AXES.index(j)
        speed=max(1,math.ceil(abs(s.data.qvel[6+i])))
        if speed>LIMITS[j]:raise ValueError('Speed outside coverage for '+j)
        b=s.model.actuator_forcerange[i]
        b[0]=max(b[0],-curve[j,str(speed),'-']['peak'])
        b[1]=min(b[1],curve[j,str(speed),'+']['peak'])
def apply(case,rows,env):
    scores,curve=evaluate(rows,env)
    if any(r['decision'] not in ('REVIEW','SHORTFALL') for r in scores):raise ValueError('Blocked by missing or incompatible evidence')
    original=Platform.drive
    def drive(s):
        original(s)
        clip(s,curve)
    Platform.drive=drive
    try:v,_=replay(case,json.loads((HERE/'release.json').read_text()))
    finally:Platform.drive=original
    return dict(case=case,steps=v['valid'],walk_pass=v['pass'],limit_ms=v['limit_ms'],
                margin_pct={j:v['margin_pct'][AXES.index(j)] for j in MODELS})
def waveform(joint,rows,source=None):
    if source and source not in peaks15.jobs:raise ValueError('Unknown demand')
    ref=bench14.read(OUT/((source or joint)+'.csv'))
    if len(ref)!=1701 or any(row['axis']!=joint for row in ref):raise ValueError('Reference mismatch')
    def remap(row):
        x=row.copy()
        if 'from_push_ms' in x:raise ValueError('Use offset_ms')
        x['from_push_ms']=x.pop('offset_ms')
        return x
    return dict(trace14.analyze(list(map(remap,rows)),list(map(remap,ref))),case=ref[0]['case'],zero='peak' if joint=='R_ankle_pitch' or source=='knee_peak' else 'push')
if __name__=='__main__':
    ap=argparse.ArgumentParser()
    ap.add_argument('path',type=Path)
    mode=ap.add_mutually_exclusive_group()
    mode.add_argument('--simulate',choices=cases()+EXTRAS+NEW)
    mode.add_argument('--waveform',choices=MODELS)
    ap.add_argument('--source',choices=peaks15.jobs)
    a=ap.parse_args()
    if a.source and not a.waveform:ap.error('--source requires --waveform')
    rows=bench14.read(a.path)
    if a.waveform:print(json.dumps(waveform(a.waveform,rows,a.source),indent=2))
    else:
        env=bench14.read(OUT/'envelope.csv')
        summary,_=evaluate(rows,env)
        print(json.dumps(summary,indent=2))
        if a.simulate:
            try:print(json.dumps(apply(a.simulate,rows,env),indent=2))
            except ValueError as e:raise SystemExit(str(e))

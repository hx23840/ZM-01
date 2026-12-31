"""Run the Day 5 controller on a named scenario without touching archived results."""
from replay12 import ROOT, evaluate, json, physics, sys
from pathlib import Path

def simulate(name):
    folder=ROOT/'results/limited'
    if name not in {f.stem for f in folder.glob('*.json')}:raise ValueError('Unknown W12 scenario')
    expected=json.loads((folder/(name+'.json')).read_text())
    settings=expected['settings']
    if settings['balance']['cap']!=2.:raise ValueError('Incompatible yaw limit')
    original=physics.M
    try:
        physics.M=ROOT/'model'
        return evaluate(settings,False),expected
    finally:physics.M=original

if __name__=='__main__':
    result,expected=simulate(sys.argv[1] if len(sys.argv)>1 else 'holdout_1')
    print(json.dumps({k:result.get(k) for k in ['kg','valid','x_mm','slip_mm','tilt_deg','peak_Nm','limit_ms','pass']},indent=2))
    if result!=expected:raise SystemExit('Archived record differs')
    print('Matches archived record')

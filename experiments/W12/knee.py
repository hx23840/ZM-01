"""Replay the back push with a weaker right knee only, preserving acceptance limits."""
from replay12 import Platform, AXES, evaluate, write_csv, OUT, json, LIMITED

def sweep():
    i=AXES.index('R_knee')
    baseline=json.loads((OUT/'force_Swing_2_B.json').read_text())
    original=Platform.__init__
    for scale in (1,.998,.997,.995,.99,.98,.95,.90):
        def init(s,c,measured=None):
            original(s,c,measured)
            s.rated[i]*=scale
            s.stall[i]*=scale
            instances.append(s)
        instances=[]
        Platform.__init__=init
        try:r=evaluate(baseline['settings'],False)
        finally:Platform.__init__=original
        if scale==1:assert r==baseline
        s,=instances
        yield dict(scale=scale,knee_Nm=float(s.max_torque[i]),knee_limit_ms=int(s.sat[i]),
                   **{k:r.get(k) for k in ['valid','limit_ms','pass','slip_mm','tilt_deg','recovery_ms','fault']})

if __name__=='__main__':
    assert LIMITED
    write_csv('knee.csv',list(sweep()))

"""Optional conservative envelope overlay, without changing the W13 plant on disk."""
from final14 import Platform,simulate,configured,AXES,KIN,np
import math,json,sys
def limit(s,curve):
    for i in KIN:
        # A nonnegative speed bin covers both directions of rotation, including braking.
        b=max(1,math.ceil(abs(s.data.qvel[6+i])))
        a=AXES[i]
        bounds=s.model.actuator_forcerange[i]
        bounds[0]=max(bounds[0],-curve[a,str(b),'-']['peak'])
        bounds[1]=min(bounds[1],curve[a,str(b),'+']['peak'])
def replay(n,curve):
    original=Platform.drive
    def cap(s):
        original(s)
        limit(s,curve)
    Platform.drive=cap
    try:r=simulate(n,configured())
    except KeyError as err:raise SystemExit('Outside measured speed coverage: '+str(err))
    finally:Platform.drive=original
    print(json.dumps(dict(case=n,valid=r['valid'],passed=r['pass'],limit_ms=r['limit_ms'],
        margins={AXES[i]:r['margin_pct'][i] for i in KIN},source='additional bench ceiling'),indent=2),file=sys.stderr)

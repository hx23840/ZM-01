"""Compare a synchronized, calibrated *output* transducer log with one reference window.
No bus writes or command generation. Input already synchronized to simulated push time.
"""
from bench14 import *
import statistics
COLUMNS='joint unit calibration from_push_ms encoder_rad shaft_Nm terminal_V supply_A case_C fault'.split()
def analyze(measured,ref):
    if len(measured)!=len(ref) or not ref:raise ValueError('Partial record')
    axis=ref[0]['axis']
    who=(measured[0]['unit'],measured[0]['calibration'])
    if not all(v.strip() for v in who):raise ValueError('Missing provenance')
    phase_error=[]
    torque_error=[]
    torque=[]
    q=[]
    V=[]
    A=[]
    C=[]
    faults=[]
    for i,(m,r) in enumerate(zip(measured,ref)):
        if set(m)!=set(COLUMNS) or m['joint']!=axis or (m['unit'],m['calibration'])!=who:
            raise ValueError('Wrong axis, columns or changed unit/calibration')
        if int(m['from_push_ms'])!=int(r['from_push_ms']) or int(r['from_push_ms'])!=i-200:
            raise ValueError('Time bases differ')
        angle,x,v,a,t=[float(m[k]) for k in COLUMNS[4:9]]
        if not all(map(math.isfinite,[angle,x,v,a,t])) or v<=0:raise ValueError('Invalid sample')
        if m['fault'] not in ('0','1'):raise ValueError('Missing fault state')
        faults.append(int(m['fault']))
        q.append(angle)
        torque.append(x)
        V.append(v)
        A.append(a)
        C.append(t)
        phase_error.append(math.degrees(angle-float(r['joint_rad'])))
        torque_error.append(x-float(r['output_Nm']))
    def rms(v):return math.sqrt(statistics.fmean(x*x for x in v))
    def peak(v):return max(map(abs,v))
    def time(v):return max(range(len(v)),key=lambda i:abs(float(v[i])))-200
    return dict(joint=axis,unit=who[0],calibration=who[1],samples=len(q),fault_samples=sum(faults),
        torque_rms_Nm=rms(torque),torque_peak_Nm=peak(torque),torque_peak_ms=time(torque),
        peak_shift_ms=time(torque)-time([r['output_Nm'] for r in ref]),
        shaft_rmse_Nm=rms(torque_error),shaft_error_peak_Nm=peak(torque_error),
        angle_rmse_deg=rms(phase_error),angle_error_peak_deg=peak(phase_error),
        min_V=min(V),max_V=max(V),min_A=min(A),max_A=max(A),max_C=max(C),
        result='HOLD' if any(faults) or max(V)>12 or min(V)<6 else 'REVIEW')
if __name__=='__main__':
    import json
    ap=argparse.ArgumentParser()
    ap.add_argument('joint', choices=[*AX,'R_hip_pitch'])
    ap.add_argument('measured',type=Path)
    ap.add_argument('--load',choices=['terrain','shoulder','knee','early','hip'])
    args=ap.parse_args()
    path=ROOT/'results'/((args.load+'_load.csv') if args.load else (args.joint+'_window.csv'))
    ref=read(path)
    if len(ref)!=1701 or any(row['axis']!=args.joint for row in ref):
        raise ValueError('Invalid reference or wrong joint')
    if args.load=='terrain':
        for row in ref:row['from_push_ms']=row.pop('from_peak_ms')
    print(json.dumps(dict(analyze(read(args.measured),ref),reference=ref[0]['case'],zero='peak' if args.load=='terrain' else 'push'),indent=2))

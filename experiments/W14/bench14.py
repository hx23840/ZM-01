"""Offline, conservative load screen. No serial I/O. See BENCH.md for the evidence contract."""
import argparse,csv,math,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parent
AX={'R_knee':'ST-3250-C001','R_shoulder':'ST-3215-C018'}
LIMITS={'R_knee':3,'R_shoulder':2}
FIELDS='unit lot trace calibration terminal_min_V terminal_max_V max_case_C safe_case_C peak_supported_Nm peak_U_Nm rms_supported_Nm rms_U_Nm backlash_deg command_delay_ms supply_ok thermal_stable continuous_ok waveform_ok no_faults'.split()
def read(p):
    with p.open(newline='',encoding='utf-8-sig') as f:
        rd=csv.DictReader(f)
        if not rd.fieldnames or len(rd.fieldnames)!=len(set(rd.fieldnames)):raise ValueError('bad headers')
        return list(rd)
def template():
    for joint,model in AX.items():
        for high in range(1,LIMITS[joint]+1):
            for sign in ('+','-'):
                yield dict(joint=joint,model=model,speed_high_rad_s=high,torque_sign=sign,**dict.fromkeys(FIELDS,''))
def save(p,rows):
    rows=list(rows)
    with p.open('w',newline='') as f:
        w=csv.DictWriter(f,rows[0])
        w.writeheader()
        w.writerows(rows)
def key(row):
    return (row['joint'],str(row['speed_high_rad_s']),row['torque_sign'])
def parse(rows):
    expected=list(template())
    if sorted(map(key,rows))!=sorted(map(key,expected)):raise ValueError('Expected one complete 10-row pair of units')
    units={}
    out={}
    for row in rows:
        j=row['joint']
        if row['model']!=AX[j] or set(row)!=set(expected[0]):raise ValueError('Wrong model or columns')
        k=key(row)
        if any(row[f] is None or not str(row[f]).strip() for f in FIELDS):
            out[k]=dict(status='MISSING')
            continue
        item=(row['lot'],row['unit'])
        if units.setdefault(j,item)!=item:raise ValueError('Cannot mix serials or lots for one joint')
        v={f:float(row[f]) for f in FIELDS[4:14]}
        if any(not math.isfinite(x) or x<0 for x in v.values()):raise ValueError('Invalid measurement')
        if any(v[f]<=0 for f in FIELDS[4:12]) or v['command_delay_ms']<=0:raise ValueError('Supply, limits, uncertainties and delay must be positive')
        if v['terminal_min_V']>v['terminal_max_V']:raise ValueError('Reversed voltage range')
        if any(row[f] not in ('yes','no') for f in FIELDS[14:]):raise ValueError('Use yes/no')
        peak=v['peak_supported_Nm']-v['peak_U_Nm']
        rms=v['rms_supported_Nm']-v['rms_U_Nm']
        # Both joints are screened for the same test supply, with 12 V as upper test boundary.
        ok=(v['terminal_min_V']>=6 and v['terminal_max_V']<=12 and v['max_case_C']<v['safe_case_C']
            and all(row[f]=='yes' for f in FIELDS[14:]) and min(peak,rms)>0)
        status='HOLD' if not ok else ('REMODEL' if v['backlash_deg']>.16 or v['command_delay_ms']>27 else 'RECORDED')
        out[k]=dict(status=status,peak=peak,rms=rms)
    return out
def score(rows,requirements):
    evidence=parse(rows)
    needs={x['joint']:x for x in requirements}
    for j in AX:
        cells=[v for k,v in evidence.items() if k[0]==j]
        req=needs[j]
        out=dict(joint=j,decision='MISSING',available_Nm='',peak_gap_Nm='',peak_margin_pct='',rms_gap_Nm='')
        statuses={v['status'] for v in cells}
        if 'HOLD' in statuses:out.update(decision='HOLD')
        elif 'MISSING' in statuses:pass
        elif float(req['speed_rad_s'])>LIMITS[j]:out.update(decision='UNCOVERED')
        else:
            peak=min(v['peak'] for v in cells)
            gap=peak-float(req['peak_Nm'])
            pct=100*gap/peak
            rgap=min(v['rms'] for v in cells)-float(req['rms_Nm'])
            decision='REVIEW'
            if rgap<=0 or pct<5:decision='SHORTFALL'
            if 'REMODEL' in statuses:decision='REMODEL'
            out.update(decision=decision,available_Nm=peak,peak_gap_Nm=gap,peak_margin_pct=pct,rms_gap_Nm=rgap)
        yield out
def torque(force_N,zero_N,arm_mm,theta_deg):
    if not all(map(math.isfinite,(force_N,zero_N,arm_mm,theta_deg))) or arm_mm<=0 or not 0<theta_deg<180:
        raise ValueError('Invalid lever geometry')
    return (force_N-zero_N)*arm_mm*.001*math.sin(math.radians(theta_deg))
def main():
    ap=argparse.ArgumentParser()
    ap.add_argument('path',type=Path)
    ap.add_argument('--simulate',choices=['stress_150_3_R_607','stress_150_2_L_83','saw_130_35','stress_150_3_R_11','stress_390_3_R_11','stress_150_3_R_47'])
    a=ap.parse_args()
    rows=read(a.path)
    out=list(score(rows,read(ROOT/'results/envelope.csv')))
    w=csv.DictWriter(sys.stdout,out[0])
    w.writeheader()
    w.writerows(out)
    if a.simulate:
        if not all(r['decision'] in ['REVIEW','SHORTFALL'] for r in out):
            raise SystemExit('Incomplete or inconsistent bench evidence. Simulation blocked.')
        from drive14 import replay
        replay(a.simulate,parse(rows))
if __name__=='__main__':main()

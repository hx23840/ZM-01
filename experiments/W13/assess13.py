"""Conservative bench screen. Each row certifies a range, never a stall point."""
from pathlib import Path
import math, csv
ROOT=Path(__file__).resolve().parent
def read(path):
    with path.open(newline='') as f:return list(csv.DictReader(f))
def blank(demands):
    for d in demands:
        yield dict(joint=d['joint'],model=d['model'],lot='',trace_id='',min_bus_V='',max_case_C='',
            speed_coverage_rad_s='',min_available_Nm='',continuous_Nm='',backlash_deg='',
            worst_delay_ms='',both_directions='',load_cell_calibrated='')

def review(demands,rows):
    refs={d['joint']:d for d in demands}
    if sorted(r['joint'] for r in rows)!=sorted(refs):raise ValueError('Missing, duplicate or unknown axis')
    for r in rows:
        name=r['joint']
        d=refs[name]
        if r['model']!=d['model']:raise ValueError(name)
        out=dict(joint=name,trace_id=r['trace_id'],status='MISSING',margin_Nm='',margin_pct='',rms_gap_Nm='')
        if any(not str(r[k] or '').strip() for k in next(blank([d]))):
            yield out
            continue
        nums=['min_bus_V','max_case_C','speed_coverage_rad_s','min_available_Nm','continuous_Nm','backlash_deg','worst_delay_ms']
        v={k:float(r[k]) for k in nums}
        if not all(math.isfinite(t) and t>=0 for t in v.values()) or any(v[k]<=0 for k in nums[:5]):
            raise ValueError(name)
        if any(r[k] not in ('yes','no') for k in ('both_directions','load_cell_calibrated')):raise ValueError(name)
        if (v['speed_coverage_rad_s']<float(d['speed_rad_s']) or
            r['both_directions']!='yes' or r['load_cell_calibrated']!='yes'):
            out.update(status='UNCOVERED')
        else:
            gap=v['min_available_Nm']-float(d['peak_Nm'])
            rms=v['continuous_Nm']-float(d['rms_Nm'])
            out.update(status='REVIEW' if min(gap,rms)>0 else 'SHORTFALL',
                       margin_Nm=gap,margin_pct=gap/v['min_available_Nm']*100,rms_gap_Nm=rms)
        yield out
if __name__=='__main__':
    import sys
    rows=list(review(read(ROOT/'results/envelope.csv'),read(Path(sys.argv[1]))))
    w=csv.DictWriter(sys.stdout,rows[0])
    w.writeheader()
    w.writerows(rows)

"""Review center retainers, horns and rear idlers, independent of case screw checks."""
from fit13 import ROOT,save,retainers
from assess13 import read
from math import isfinite
import csv,sys

FLAGS=['thread_confirmed','engagement_reviewed','axial_clearance','free_rotation','disc_fit','peripheral_screws_checked']

def blank():
    for r in retainers():
        yield dict(cad_id=r['cad_id'],lot='',disc_id='',measured_center_thread='',length_nom_mm='',
                   drawing_or_record='',**dict.fromkeys(FLAGS,''))

def assess(rows):
    refs={r['cad_id']:r for r in retainers()}
    if sorted(row['cad_id'] for row in rows)!=sorted(refs):
        raise ValueError('Each of the 29 center retainers must occur once')
    for row in rows:
        ref=refs[row['cad_id']]
        answers=[row[k] for k in FLAGS]
        if any(a not in ('','yes','no') for a in answers):raise ValueError('Use yes or no')
        wrong='no' in answers
        if row['length_nom_mm']:
            length=float(row['length_nom_mm'])
            if not isfinite(length) or length<=0:raise ValueError('Invalid length')
            if ref['drawing_length_mm']!='UNKNOWN' and length!=ref['drawing_length_mm']:wrong=True
        if row['measured_center_thread'] and row['measured_center_thread']!=ref['center_thread']:wrong=True
        missing=any(not (row[k] or '').strip() for k in ('lot','disc_id','measured_center_thread',
                    'length_nom_mm','drawing_or_record',*FLAGS))
        yield dict(cad_id=row['cad_id'],status='MISMATCH' if wrong else 'MISSING' if missing else 'REVIEW',
                   drawing_length_mm=ref['drawing_length_mm'],center_thread=ref['center_thread'],
                   source=row['drawing_or_record'])
if __name__=='__main__':
    if len(sys.argv)==1:
        p=ROOT/'disc_inspection.csv'
        if not p.exists():save(p,blank())
    else:
        rows=list(assess(read(ROOT/sys.argv[1])))
        w=csv.DictWriter(sys.stdout,rows[0])
        w.writeheader()
        w.writerows(rows)

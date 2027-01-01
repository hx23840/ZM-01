"""Create a new review archive with the W15 replay dependencies and measured-evidence templates."""
from common import *
import hashlib,zipfile
def inputs():
 for p in D.rglob('*'):
  if p.is_file() and p.name!='SHA256SUMS' and not p.name.startswith('.') and '__pycache__' not in p.parts:yield p
 for p in (P/'LICENSES').glob('*.txt'):yield p
 for p in (P/'plan').glob('day06*'):yield p
 for k in ['plan/plan.md','plan/plan.en.md','design/SDS/ZM-01-SDS.md','design/SDS/ZM-01-SDS.en.md','experiments/W02/bus.py','experiments/W02/README.md','experiments/W02/README.en.md']:yield P/k
 for p in H.iterdir():
  if p.suffix in ('.py','.csv','.md','.npz','.json') and p.name!='shoulder_peak.csv':yield p
 for i in range(8,16):
  root=E/('W%02d'%i)
  for p in root.iterdir():
   if p.is_file() and (p.suffix in ('.py','.cpp','.md','.json','.txt','.xml','.csv') or p.name=='NOTICE'):yield p
  for sub in ('model','LICENSES'):
   for p in (root/sub).glob('*'):
    if p.suffix in ('.json','.xml','.csv','.txt'):yield p
  if i>=12:
   for p in (root/'results').rglob('*'):
    if p.is_file() and (p.suffix in ('.csv','.json') or p.name=='surfaces.npz'):yield p
if __name__=='__main__':
 file=P/'ZM-01-Day06-G1.zip'
 assert not file.exists()
 f=sorted(set(inputs()))
 for v in f:assert v.is_file() and v.resolve()==v,v
 digests={rel(v):hashlib.sha256(v.read_bytes()).hexdigest() for v in f}
 manifest=D/'SHA256SUMS'
 manifest.write_text(''.join(h+'  '+k+'\n' for k,h in digests.items()))
 with zipfile.ZipFile(file,'x',zipfile.ZIP_DEFLATED,compresslevel=4) as z:
  for v in f+[manifest]:z.write(v,rel(v))
 with zipfile.ZipFile(file) as z:
  assert z.testzip() is None and len(z.namelist())==len(digests)+1
  for k,h in digests.items():assert hashlib.sha256(z.read(k)).hexdigest()==h
  print(len(digests),file.stat().st_size)

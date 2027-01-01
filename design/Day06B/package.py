"""Build the standalone review archive without modifying Day 6."""
from shared import *
import zipfile
def main():
 file=P/'ZM-01-Day06B-G1.zip'
 source=D/'SHA256SUMS'
 inputs={p:h for h,p in (line.split('  ',1) for line in source.read_text().splitlines())}
 inputs[str(source.relative_to(P))]=digest(source)
 for v in [P/'agent.md']+list(X.rglob('*')):
  if not v.is_file() or v.name.startswith('.') or '__pycache__' in v.parts or v.name=='SHA256SUMS':continue
  assert v.resolve()==v
  inputs[str(v.relative_to(P))]=digest(v)
 text=''.join(h+'  '+p+'\n' for p,h in sorted(inputs.items()))
 manifest=X/'SHA256SUMS'
 manifest.write_text(text)
 with zipfile.ZipFile(file,'x',zipfile.ZIP_DEFLATED,compresslevel=3) as z:
  for p in sorted(inputs):z.write(P/p,p,compress_type=zipfile.ZIP_STORED if p.endswith(('.npz','.png')) else zipfile.ZIP_DEFLATED)
  z.write(manifest,str(manifest.relative_to(P)))
 with zipfile.ZipFile(file) as z:
  assert len(z.namelist())==len(inputs)+1 and z.read(str(manifest.relative_to(P))).decode()==text
  for p,h in inputs.items():assert hashlib.sha256(z.read(p)).hexdigest()==h,p
 file.with_suffix('.zip.sha256').write_text(digest(file)+'  '+file.name+'\n')
 print(file,len(inputs),file.stat().st_size)
if __name__=='__main__':main()

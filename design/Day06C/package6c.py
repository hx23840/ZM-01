"""Portable subset of unchanged inputs and all Day 6C evidence."""
from pathlib import Path
import hashlib,zipfile,re
Y=Path(__file__).resolve().parent;P=Y.parents[1];B=Y.parent/'Day06B'
def digest(data):return hashlib.sha256(data).hexdigest()
def main():
 files={}
 for row in (B/'SHA256SUMS').read_text().splitlines():
  h,p=row.split('  ',1)
  assert digest((P/p).read_bytes())==h,p
  # Include prior scripts, records and baseline flat poses, omit other controllers' large motion logs.
  if p.startswith('design/Day06B/') and p.endswith('.npz') and not p.endswith('t02_midpoint.npz'):continue
  if p.startswith('design/Day06B/') and len(Path(p).parts)>3 and Path(p).parts[2] not in ['midpoint','profiles']:continue
  files[p]=h
 for p in Y.rglob('*'):
  if p.is_file() and not p.name.startswith('.') and '__pycache__' not in p.parts and p.name!='SHA256SUMS':
   assert p.resolve()==p
   files[str(p.relative_to(P))]=digest(p.read_bytes())
 for p in Y.glob('*.md'):
  for url in re.findall(r'\]\(([^()]+)\)',p.read_text()):
   if not url.startswith('https://') and url!='SHA256SUMS':assert str((Y/url).resolve().relative_to(P)) in files,url
 manifest=Y/'SHA256SUMS'
 manifest.write_text(''.join(h+'  '+p+'\n' for p,h in sorted(files.items())))
 files[str(manifest.relative_to(P))]=digest(manifest.read_bytes())
 archive=P/'ZM-01-Day06C-124.zip'
 with zipfile.ZipFile(archive,'x',zipfile.ZIP_DEFLATED,compresslevel=3) as z:
  for p in sorted(files):z.write(P/p,p,compress_type=zipfile.ZIP_STORED if p.endswith(('.npz','.png')) else zipfile.ZIP_DEFLATED)
 with zipfile.ZipFile(archive) as z:
  assert len(z.namelist())==len(files)
  for k,h in files.items():assert digest(z.read(k))==h,k
 archive.with_suffix('.zip.sha256').write_text(digest(archive.read_bytes())+'  '+archive.name+'\n')
 print('archive verified',len(files),archive.stat().st_size)
if __name__=='__main__':main()

from pathlib import Path
import csv,json,math,hashlib
X=Path(__file__).resolve().parent
D=X.parent/'Day06';H=X.parent/'W15-handoff';P=X.parents[1]
def read(p):
 with Path(p).open(newline='',encoding='utf-8-sig') as f:
  r=csv.DictReader(f)
  assert r.fieldnames and len(set(r.fieldnames))==len(r.fieldnames)
  return list(r)
def write(p,rows):
 data=list(rows)
 with (X/p).open('w',newline='') as f:
  w=csv.DictWriter(f,list(data[0]),lineterminator='\n');w.writeheader();w.writerows(data)
def js(p):return json.loads(Path(p).read_text())
def digest(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()

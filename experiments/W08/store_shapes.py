"""Local B-Rep reuse for development and repeat checks. Run from a trusted source tree."""
from parts import *
import hashlib
folder=P/'cache'
def version():return hashlib.sha256((P/'parts.py').read_bytes()+(P/'skeleton.py').read_bytes()).hexdigest()
def save():
    folder.mkdir(exist_ok=True)
    meta={}
    for k,(body,s,*etc) in parts.items():
        s.exportBrep(str(folder/(k+'.brep')))
        meta[k]=[body,*etc]
    (folder/'build.json').write_text(json.dumps(dict(version=version(),parts=meta)))
def restore():
    path=folder/'build.json'
    if path.exists() and (d:=json.loads(path.read_text()))['version']==version():
        parts.clear()
        for k,(body,*etc) in d['parts'].items():parts[k]=(body,cq.Shape.importBrep(str(folder/(k+'.brep'))),*etc)
    else:
        make();save()
    from channels import apply
    apply()

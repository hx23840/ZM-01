from pathlib import Path
import sys
ROOT=Path(__file__).resolve().parent
R=ROOT/'results'
OLD=ROOT.parent/'W13'
sys.path.insert(0,str(OLD))
import verify13 as prior
from verify13 import AXES,Platform,Candidate,platform_test,cases,OPTIONS,ProcessPoolExecutor,mj,json,np
from fit13 import save
def record(name,where=prior.T):
    return json.loads((where/(name+'.json')).read_text())
K='stress_150_3_R_607'
S='stress_150_2_L_83'

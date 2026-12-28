"""Contact shape sensitivity. Run in this directory. No render context needed."""
import csv
from pathlib import Path
import numpy as np
import mujoco as mj
import test_run
from model import build, ROOT

def fixed_model(*args,**kw):
    m=build(*args,**kw)
    kw['round_tire']=False
    ref=build(*args,**kw)
    for attr in ['body_mass','body_inertia','body_ipos','body_iquat']:
        getattr(m,attr)[:]=getattr(ref,attr)
    mj.mj_setConst(m,mj.MjData(m))
    for attr in ['body_mass','body_inertia','body_ipos','body_iquat','dof_M0']:
        np.testing.assert_allclose(getattr(m,attr),getattr(ref,attr),atol=1e-11,rtol=1e-11)
    return m

def main():
    print('MuJoCo',mj.__version__)
    records=[]
    for fixed in [True,False]:
        test_run.build=fixed_model if fixed else build
        for shape in ['turn','front','rear','both']:
            name=('fixed_' if fixed else 'auto_')+shape
            data=test_run.run(name,turn=10,round_tire=shape)
            print(name,data['yaw_deg'][-1],flush=True)
            records.append([name,data['yaw_deg'][-1]])
    with (ROOT/'results.csv').open('w',newline='') as f:
        w=csv.writer(f);w.writerow(['case','final_yaw_deg']);w.writerows(records)
if __name__=='__main__':main()

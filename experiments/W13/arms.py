from screening import fork
from walk13 import *
def tune(name):
    test=fork(name)
    for ramp in [50,85]:
        for h,k,a in [(0,0,0),(0,12,0),(8,0,4)]:
            for arm in [-75,-45,-25,25,45,75]:
                z,tr=test([h,k,a,arm],threshold=.21,ramp=ramp,dwell=125,release=180)
                print(name,ramp,h,k,a,arm,*z,flush=True)
if __name__=='__main__':
    with ProcessPoolExecutor(2) as pool:list(pool.map(tune,['force_Swing_2_B','force_Swing_3_B']))

from screening import fork
from walk13 import *
def tune(name):
    test=fork(name)
    for ramp in [45,65]:
        for h,k,a in [(8,0,4),(4,6,4),(4,0,10),(8,-3,8),(10,0,2),(6,3,3)]:
            for leg in [-30,-15,0,15,30]:
                z,tr=test([h,k,a,-60,leg],threshold=.21,ramp=ramp,dwell=90,release=220)
                print(name,ramp,h,k,a,leg,*z,flush=True)
if __name__=='__main__':
    with ProcessPoolExecutor(2) as pool:list(pool.map(tune,['force_Swing_2_B','force_Swing_3_B']))

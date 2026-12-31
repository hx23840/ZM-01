from screening import fork
from walk13 import *
def tune(name):
    test=fork(name)
    for ramp in [55,75,100]:
        for h,k,a in [(0,12,0),(0,16,0),(4,8,0),(8,4,0),(0,0,12),(0,0,18),(4,4,6),(6,0,8),(10,0,4),(0,8,6),(0,12,-4),(8,4,-4),(10,-4,6)]:
            z,tr=test([h,k,a],threshold=.21,ramp=ramp,dwell=110,release=180)
            print(name,ramp,h,k,a,*z,flush=True)
if __name__=='__main__':
    with ProcessPoolExecutor(2) as pool:list(pool.map(tune,['force_Swing_2_B','force_Swing_3_B']))

from screening import fork
from walk13 import *
def tune(name):
    test=fork(name)
    for release in [300,350,400,450,500]:
        for dwell in [110,140,175]:
            for m in [(6,3,3,-60,-15),(8,0,4,-60,-15)]:
                z,tr=test(m,threshold=.21,ramp=45,dwell=dwell,release=release,frames=140)
                print(name,release,dwell,m[0],*z,flush=True)
if __name__=='__main__':
    with ProcessPoolExecutor(2) as pool:list(pool.map(tune,['force_Swing_2_B','force_Swing_3_B']))

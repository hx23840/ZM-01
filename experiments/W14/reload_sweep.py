import screen14
from reload14 import Reload
from setup14 import *
def probe(n):
    screen14.Lateral=Reload
    branch=screen14.fork(n)
    for mm in [.9,1.6,-.9,2.2,.45,-1.6]:
        branch(30,1.35,-4,1210,mm)
if __name__=='__main__':
    with ProcessPoolExecutor(4) as pool:list(pool.map(probe,['stress_150_3_R_11',K,'stress_150_3_R_47','stress_150_3_R_201']))

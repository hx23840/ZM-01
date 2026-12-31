from screen14 import *
def sample(name):
    branch=fork(name)
    for x in [10,14,8,16,18,6]:
        for mm in [0,1.0]:
            branch(20,mm,x,1100)
if __name__=='__main__':
    with ProcessPoolExecutor(4) as pool:list(pool.map(sample,[K,S,'stress_150_3_R_201','stress_150_3_R_47']))

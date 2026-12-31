from screen14 import *
def run(n):
    b=fork(n)
    for late in [4,6,2,8]:
        for mm in [1.7,2.4,1.35]:
            b(30,mm,-late,1050)
if __name__=='__main__':
    with ProcessPoolExecutor(4) as pool:list(pool.map(run,[K,S,'stress_150_3_R_201','stress_150_3_R_47']))

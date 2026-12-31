from verify_transfer import *
if __name__=='__main__':
    # Report the complete run even if the short branch looks promising.
    with ProcessPoolExecutor(4) as pool:
        list(pool.map(run,[(n,m,45,.21,d,r) for m in [(6,3,3,-60,-15),(8,0,4,-60,-15)] for d,r in [(90,220),(85,120),(120,300)] for n in ['force_Swing_2_B','force_Swing_3_B']]))

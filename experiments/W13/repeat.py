from walk13 import *
if __name__=='__main__':
    tag='high'
    params=dict(raise_mm=9,bias_mm=19)
    pending=[n for n in cases() if not (R/tag/(n+'.json')).exists()]
    pending.sort(key=lambda n: (n.startswith('stress'),n.startswith('force')))
    with ProcessPoolExecutor(4) as pool:
        list(pool.map(batch,[(tag,n,params,0.) for n in pending]))

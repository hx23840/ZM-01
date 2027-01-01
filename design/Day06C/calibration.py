from pilot6c import *
if __name__=='__main__':
 factor=float(sys.argv[1])
 names=[n for n in cases() if g.js(B/'midpoint'/(n+'.json'))['settings']['balance'].get('drift')]
 assert len(names)==8
 batch([('trim'+str(factor),n,dict(trim=factor,lift=.6,hip=1.6)) for n in reversed(names)],4)

from pilot6d import *
if __name__=='__main__':
 probes([('reduce',n,dict(knee_mrad=-1.5,ankle_mrad=1.5)) for n in tests[:2]]+[('reduce2',n,dict(knee_mrad=-3.,ankle_mrad=1.5)) for n in tests[:2]])

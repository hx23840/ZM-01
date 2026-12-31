"""Analytic point, face, edge, vertex, crossing and terminal checks."""
from harness import load_lib,np,sys
if __name__=='__main__':
    lib=load_lib(sys.argv[1])
    tri=np.array([[[0,0,0],[10,0,0],[0,10,0]]],dtype='d')
    i=np.array([17],'i')
    lines=np.array([[[1,1,-3],[1,1,1]],[[2,2,1],[3,1,1]],[[1,-2,0],[1,-1,0]],
                    [[-3,-4,0],[-6,-8,0]],[[1,1,0],[1,1,10]]],dtype='d')
    for terminal in (0,1):
        t=np.array([terminal],'i')
        tree=lib.create(1,tri.ctypes.data,i.ctypes.data,t.ctypes.data)
        flags=np.zeros((len(lines),2))
        flags[-1,0]=2.05
        best=np.full(len(lines),10.)
        ids=np.full(len(lines),-1,'i')
        lib.query(tree,len(lines),lines.ctypes.data,flags.ctypes.data,best.ctypes.data,ids.ctypes.data)
        lib.release(tree)
        assert np.allclose(best,[0,1,1,5,2.05*terminal]) and np.all(ids==17)
    print('10 distance checks passed')

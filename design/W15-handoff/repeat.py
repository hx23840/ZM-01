"""Verify determinism and recover the complete base orientation for playback."""
from test_t02 import *
def repeat():
    prev=Platform.observe
    poses=[]
    def capture(s):
        prev(s)
        if s.tick%5==0:poses.append(s.data.qpos.copy())
    before=[(HERE/n).read_bytes() for n in ('T02.csv','T02.json')]
    import test_t02
    import tempfile
    try:
        Platform.observe=capture
        with tempfile.TemporaryDirectory() as temp:
            test_t02.HERE=Path(temp)
            test_t02.run()
            assert before==[(Path(temp)/n).read_bytes() for n in ('T02.csv','T02.json')]
    finally:
        Platform.observe=prev
        test_t02.HERE=HERE
    np.savez_compressed(HERE/'pose.npz',q=np.array(poses))
    print('Identical T02 trace and result',len(poses))
if __name__=='__main__':repeat()

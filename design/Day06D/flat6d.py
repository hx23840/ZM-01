from simulate6d import *
import gait,validate,sweep,shared
def main():
 # Redirect every derived output to this revision, keeping the archive immutable.
 gait.X=validate.X=sweep.X=shared.X=Y
 gait.t02('final',policy(**g.js(Y/'policy.json')))
 d,steps=validate.check('final')
 shared.write('T02.csv',[d]);shared.write('steps.csv',steps)
 bounds=sweep.models()
 check=sweep.screen('final',bounds,g.library())
 shared.write('continuous.csv',[check])
 old=np.load(B/'t02_midpoint.npz')
 with np.load(Y/'t02_final.npz') as z:
  same=all(np.array_equal(old[k],z[k]) for k in old.files)
 assert check['linear_bound_mm']>=3
 if same:
  assert all(int(r['overlaps'])==0 for file in ('midpoint-whole.csv','midpoint-wires.csv') for r in g.read(B/file))
 else:validate.envelope('final')
 print('identical flat poses and telemetry',same,check,flush=True)
if __name__=='__main__':main()

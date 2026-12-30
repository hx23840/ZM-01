"""Check each convex warning at its worst reported sample with the original B-Rep."""
from design import *
from OCP.BRepAlgoAPI import BRepAlgoAPI_Common
original_op=cq.Shape._bool_op
def serial(self,args,tools,op,parallel=True):return original_op(self,args,tools,op,False)
def main():
    cq.Shape._bool_op=serial
    from store_shapes import restore
    try:restore()
    finally:cq.Shape._bool_op=original_op
    print("Built",len(parts),flush=True)
    tasks=[]
    q=np.load(R/'walk.npz')
    for mm,t,a,b,_ in json.loads((R/'sweep.json').read_text())['overlap_pairs']:
        tasks.append(('walk',t,a,b,mm,q['q'][np.searchsorted(q['ms'],t),7:]))
    # Record the deepest hull warning for each pair along this trajectory.
    rows=[]
    for mode,t,a,b,mm,angles in tasks:
        f=frames(angles,origin=(0,0,0))
        def posed(k):
            link,obj,*_=parts[k]
            return obj.moved(location(f[link]))
        left,right=posed(a),posed(b)
        vol=left._bool_op((left,),(right,),BRepAlgoAPI_Common(),False).Volume()
        rows.append([mode,t,a,b,mm,round(vol,6)])
        if len(rows)%50==0:print(len(rows),len(tasks),flush=True)
    assert len(tasks)==len(rows)>0
    with (R/'refine.csv').open('w',newline='') as f:
        w=csv.writer(f);w.writerow('scan ms_or_deg first second hull_mm overlap_mm3'.split());w.writerows(rows)
    bad=[r for r in rows if r[-1]>.001]
    print('Checks',len(rows),'bad',len(bad),bad[:12])
if __name__=='__main__':main()

import sys
from walk13 import BASE
sys.path.insert(0,str(BASE))
from replay12 import ROOT,physics,evaluate,ProcessPoolExecutor,json
physics.M=ROOT/'model'
def probe(t):
 name,params=t
 c=json.loads((ROOT/'results/limited'/(name+'.json')).read_text())['settings']
 c['balance'].update(params)
 try:r=evaluate(c,False)
 except Exception as e:print(e,flush=True);return
 print('RESULT',name,params,r['pass'],r['valid'],r['fault'],r['tilt_deg'],r['slip_mm'],r['limit_ms'],r['peak_axis'],max(r['torque'][2:10:5]),max(r['rms'][2:10:5]),r['peak_Nm'],flush=True)
if __name__=='__main__':
 with ProcessPoolExecutor(5) as pool:list(pool.map(probe,[(n,dict(raise_mm=h,bias_mm=b)) for n in ['force_Swing_2_B','stress_150_3_R_201','force_Swing_3_B'] for h,b in [(5,16),(7,16),(9,16),(11,16),(9,19),(7,19),(9,13),(7,13)]]))

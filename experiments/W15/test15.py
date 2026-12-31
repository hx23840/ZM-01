"""Synthetic, in-memory checks. Never save generated readings to evidence files."""
import unittest
from types import SimpleNamespace
from bench15 import *
class BenchTest(unittest.TestCase):
    def setUp(self):
        self.env=[dict(joint=j,peak_Nm=1.40,rms_Nm=.5,speed_rad_s=LIMITS[j]) for j in MODELS]
        self.rows=blank()
        for r in self.rows:
            r.update(dict(zip(bench14.FIELDS,['mock-'+r['joint'],'test','synthetic','test',11.7,11.99,40,50,1.6,.02,.6,.01,.1,26]+['yes']*5)))
    def test_schema(self):
        self.assertEqual(24,len(self.rows))
        self.assertEqual([{k:str(v) for k,v in r.items()} for r in blank()],bench14.read(HERE/'bench_input.csv'))
        self.assertTrue(all(r['decision']=='MISSING' for r in evaluate(blank(),self.env)[0]))
        self.assertRaises(ValueError,apply,HIP,blank(),self.env)
        self.assertEqual(len(list(bench14.template())),10)
    def test_safety(self):
        self.assertTrue(all(r['decision']=='REVIEW' for r in evaluate(self.rows,self.env)[0]))
        for key,x,status in [('calibration','','MISSING'),('terminal_max_V',12.1,'HOLD'),('max_case_C',50,'HOLD'),('no_faults','no','HOLD'),('command_delay_ms',28,'REMODEL'),('peak_supported_Nm',1.49,'SHORTFALL')]:
            rows=[dict(self.rows[0],**{key:x})]+self.rows[1:]
            self.assertEqual(evaluate(rows,self.env)[0][0]['decision'],status)
        self.assertRaises(ValueError,evaluate,self.rows[:-1],self.env)
        self.assertRaises(ValueError,evaluate,[dict(self.rows[0],unit='mixed')]+self.rows[1:],self.env)
    def test_overlay(self):
        s=SimpleNamespace(model=SimpleNamespace(actuator_forcerange=np.tile([-1.6,1.7],(15,1))),data=SimpleNamespace(qvel=np.zeros(21)))
        _,c=evaluate(self.rows,self.env)
        s.model.actuator_forcerange[6,0]=-1.1
        clip(s,c)
        self.assertEqual(s.model.actuator_forcerange[6,0],-1.1)
        self.assertAlmostEqual(s.model.actuator_forcerange[6,1],1.58)
        self.assertEqual(s.model.actuator_forcerange[1,1],1.7)
        s.data.qvel[11]=1.001
        self.assertRaises(ValueError,clip,s,c)
    def test_wave(self):
        for j in MODELS:
            ref=bench14.read(OUT/(j+'.csv'))
            rows=[dict(joint=j,unit='mock',calibration='test',offset_ms=r['offset_ms'],encoder_rad=r['joint_rad'],shaft_Nm=r['output_Nm'],terminal_V=11.7,supply_A=1,case_C=27,fault='0') for r in ref]
            self.assertEqual(waveform(j,rows)['shaft_rmse_Nm'],0)
            self.assertRaises(ValueError,waveform,j,rows[1:])
            rows[0]['fault']='1'
            self.assertEqual(waveform(j,rows)['result'],'HOLD')
    def test_more_windows(self):
        for key,(name,i) in peaks15.jobs.items():
            ref=bench14.read(OUT/(key+'.csv'))
            rows=[dict(joint=AXES[i],unit='mock',calibration='test',offset_ms=r['offset_ms'],encoder_rad=r['joint_rad'],shaft_Nm=r['output_Nm'],terminal_V=11.7,supply_A=1,case_C=27,fault='0') for r in ref]
            self.assertEqual(waveform(AXES[i],rows,key)['case'],name)
            self.assertRaises(ValueError,waveform,'R_hip_roll',rows,key)
    def test_policy(self):
        cfg=json.loads((HERE/'release.json').read_text())
        self.assertEqual(cfg,dict(pitch_step=.012))
        self.assertEqual(len(set(NEW)),16)
        self.assertEqual(len(set(EXTRAS)),8)
        self.assertTrue((record(HIP,OUT/'release')['margin_pct'][6])>20)
        self.assertTrue((record(HIP,T)['margin_pct'][6])<3)
if __name__=='__main__':unittest.main()

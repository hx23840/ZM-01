import unittest
from types import SimpleNamespace
from bench14 import *
from drive14 import limit
from setup14 import np
class Bench(unittest.TestCase):
    def setUp(self):
        self.require=[dict(joint=j,peak_Nm=1.4 if j=='R_knee' else .7,rms_Nm=.4 if j=='R_knee' else .05,speed_rad_s=LIMITS[j]) for j in AX]
        self.samples=list(template())
        for r in self.samples:
            r.update(dict(zip(FIELDS,['sample','test','synthetic','test',11.7,11.99,40,50,1.6,.02,.6,.01,.1,26]+['yes']*5)))
    def result(self,**overrides):
        return list(score([dict(self.samples[0],**overrides)]+self.samples[1:],self.require))[0]['decision']
    def test_templates(self):
        self.assertEqual(len(self.samples),10)
        self.assertTrue(all(r['decision']=='MISSING' for r in score(read(ROOT/'bench_input.csv'),self.require)))
    def test_measurement(self):
        self.assertAlmostEqual(torque(31,1,50,90),1.5)
        self.assertAlmostEqual(torque(-29,1,50,30),-.75)
        self.assertRaises(ValueError,torque,1,0,-50,90)
    def test_metadata(self):
        for key in ('unit','lot','trace','calibration'):
            self.assertEqual(self.result(**{key:''}),'MISSING')
        for f in ('unit','lot','model','torque_sign'):
            self.assertRaises(ValueError,self.result,**{f:'bad'})
        self.assertRaises(ValueError,parse,self.samples[:-1])
        self.assertRaises(ValueError,parse,self.samples[1:]+[self.samples[-1]])
    def test_numeric(self):
        for f in FIELDS[4:14]:self.assertRaises(ValueError,self.result,**{f:'nan'})
        self.assertRaises(ValueError,self.result,peak_U_Nm=0)
        self.assertRaises(ValueError,self.result,terminal_max_V=10)
        self.assertRaises(ValueError,self.result,command_delay_ms=-1)
        self.assertRaises(ValueError,self.result,waveform_ok='0')
    def test_coverage(self):
        self.assertEqual(self.result(),'REVIEW')
        self.assertEqual(self.result(peak_supported_Nm=1.48),'SHORTFALL')
        self.assertEqual(self.result(rms_supported_Nm=.41),'SHORTFALL')
        self.assertEqual(self.result(backlash_deg=.3),'REMODEL')
        self.assertEqual(self.result(command_delay_ms=28),'REMODEL')
        self.assertEqual(self.result(command_delay_ms=29,peak_supported_Nm=1.35),'REMODEL')
        self.require[0]['speed_rad_s']=3.01
        self.assertEqual(self.result(),'UNCOVERED')
    def test_interlocks(self):
        for f in FIELDS[14:]:self.assertEqual(self.result(**{f:'no'}),'HOLD')
        self.assertEqual(self.result(max_case_C=50),'HOLD')
        self.assertEqual(self.result(terminal_max_V=12.01),'HOLD')
        self.assertEqual(self.result(terminal_min_V=5.5),'HOLD')
    def test_drive(self):
        s=SimpleNamespace(model=SimpleNamespace(actuator_forcerange=np.tile([-1.8,1.8],(15,1))),
                          data=SimpleNamespace(qvel=np.zeros(21)))
        c=parse(self.samples)
        c['R_knee','2','-']['peak']=1.15
        s.data.qvel[13]=-1.02
        s.model.actuator_forcerange[12,1]=.6
        limit(s,c)
        self.assertAlmostEqual(s.model.actuator_forcerange[7,0],-1.15)
        self.assertAlmostEqual(s.model.actuator_forcerange[7,1],1.58)
        self.assertAlmostEqual(s.model.actuator_forcerange[12,1],.6)
        self.assertTrue((s.model.actuator_forcerange[2]==[-1.8,1.8]).all())
        s.data.qvel[18]=2.01
        self.assertRaises(KeyError,limit,s,c)

class Trace(unittest.TestCase):
    def setUp(self):
        from trace14 import COLUMNS
        self.reference=[dict(axis='R_knee',from_push_ms=-200+i,joint_rad=.1,output_Nm=-i*.3) for i in range(3)]
        self.measured=[dict(zip(COLUMNS,['R_knee','sample','test',-200+i,.1,-i*.3,11.9,1,25,'0'])) for i in range(3)]
    def test_timing(self):
        from trace14 import analyze
        r=analyze(self.measured,self.reference)
        self.assertEqual(r['shaft_rmse_Nm'],0.)
        self.assertEqual(r['peak_shift_ms'],0)
        self.assertEqual(r['torque_peak_ms'],-198)
        self.measured[1]['fault']='1'
        self.assertEqual(analyze(self.measured,self.reference)['result'],'HOLD')
    def test_bad_rows(self):
        from trace14 import analyze
        self.assertRaises(ValueError,analyze,self.measured[:-1],self.reference)
        for key,bad in [('encoder_rad','nan'),('shaft_Nm','inf'),('from_push_ms',-1),('calibration',''),('joint','L_knee')]:
            self.assertRaises(ValueError,analyze,[dict(self.measured[0],**{key:bad})]+self.measured[1:],self.reference)

if __name__=='__main__':unittest.main()

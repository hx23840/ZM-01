from bench_check import *
import unittest
class InputTest(unittest.TestCase):
    def test_old_bins(self):
        with self.assertRaisesRegex(ValueError,'R_knee'):evaluate(W/'bench_input.csv')
    def test_template(self):
        self.assertEqual(len(read(HERE/'input-26.csv')),26)
        self.assertEqual([x['decision'] for x in evaluate(HERE/'input-26.csv')],['MISSING']*5)
        self.assertRaises(ValueError,evaluate,HERE/'input-26.csv','level')
    def test_top(self):
        last=[i for i in intervals() if i['axis']=='R_knee'][-1]
        self.assertEqual((last['speed_high_rad_s'],last['through_rad_s']),(4,3.00961))
        self.assertEqual(bench15.LIMITS['R_knee'],3)
    def test_waveforms(self):
        from capture import JOBS,record,OUT
        import numpy as np
        for k,(n,i,metric) in JOBS.items():
            a=read(HERE/(k+'.csv'))
            v=record(n,OUT/'release')
            self.assertEqual(len(a),v['time_ms'])
            self.assertTrue(all(int(x['tick_ms'])==j and int(x['from_push_ms'])==j-v['start_ms'] for j,x in enumerate(a,1)))
            u=np.array([float(x['output_Nm']) for x in a])
            self.assertAlmostEqual(np.max(abs(u)),v['torque'][i],delta=1e-6)
            self.assertAlmostEqual(np.sqrt(np.mean(u*u)),v['rms'][i],delta=1e-6)
            self.assertAlmostEqual(max(abs(float(x['speed_rad_s'])) for x in a),v['max_rad_s'][i],delta=1e-5)
if __name__=='__main__':unittest.main()

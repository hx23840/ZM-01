"""Offline checks. Frames other than the published position exchange are synthetic."""
import unittest
import sts_read as sts
import fit13 as fit

def packet(payload,unit=1,status=0):
    data=bytes([unit,len(payload)+2,status])+bytes(payload)
    return b'\xff\xff'+data+bytes([255-sum(data)%256])

class Port:
    def __init__(self):
        self.sent=[]
        self.buffer=bytearray()
    def write(self,b):
        self.sent.append(b)
        if len(self.sent)==1:self.buffer.extend(packet([2,3,0,7,8,1,0]))
        else:self.buffer.extend(packet([24,5,1,128,25,4,119,37,0,0,1,0,8,4,128]))
        return len(b)
    def read(self,n):
        b=self.buffer[:min(3,n)]
        del self.buffer[:len(b)]
        return bytes(b)
    def flush(self):pass

class Protocol(unittest.TestCase):
    def test_example(self):
        self.assertEqual(sts.request(1,56,2),bytes.fromhex('ff ff 01 04 02 38 02 be'))
        self.assertEqual(int.from_bytes(sts.response(bytes.fromhex('ff ff 01 04 00 18 05 dd'),1,2),'little'),1304)
    def test_readonly(self):
        for args in [(254,56,2),(255,0,7),(1,40,1),(1,56,16),(-1,0,7)]:
            self.assertRaises(ValueError,sts.request,*args)
    def test_reject(self):
        ok=packet([24,5])
        for p in [ok[:-1],ok+b'0',ok[:-1]+b'0',packet([24,5],2),packet([24,5],1,1),sts.request(1,56,2)]:
            self.assertRaises(ValueError,sts.response,p,1,2)
        self.assertRaises(ValueError,sts.decode,1,packet([1,2,1,4,5,1,0]),packet([0]*15))
        self.assertRaises(ValueError,sts.decode,1,packet([1,2,0,4,5,2,0]),packet([0]*15))
        self.assertRaises(ValueError,sts.signed,2048,10)
    def test_stream(self):
        p=Port()
        data=sts.capture(p,1)
        self.assertEqual(p.sent,[sts.request(1,0,7),sts.request(1,56,15)])
        self.assertEqual([data[k] for k in ('position_counts','speed_raw','duty_pct','bus_V','temperature_C','current_mA','checked')],
                         [1304,-1,-2.5,11.9,37,-26,'REVIEW'])
    def test_device_error(self):
        data=sts.decode(1,packet([1,2,0,4,5,1,0]),packet([0]*9+[2]+[0]*5))
        self.assertEqual(data['checked'],'DEVICE_STATUS')

class Mechanical(unittest.TestCase):
    @classmethod
    def setUpClass(cls):cls.rows=list(fit.template())
    def test_centers(self):
        from joints13 import blank,assess,FLAGS
        items=list(blank())
        self.assertEqual(sum(x['status']=='MISSING' for x in assess(items)),29)
        a=next(x for x in items if x['cad_id']=='L_elbow_rear_keeper')
        a.update(lot='test',disc_id='fixture',measured_center_thread='PA3.0',length_nom_mm='5',
                 drawing_or_record='SYNTHETIC',**dict.fromkeys(FLAGS,'yes'))
        self.assertEqual(sum(x['status']=='REVIEW' for x in assess(items)),1)
        a['length_nom_mm']='6'
        self.assertEqual(sum(x['status']=='MISMATCH' for x in assess(items)),1)
        self.assertRaises(ValueError,list,assess(items[1:]))
    def test_ids(self):
        self.assertRaises(ValueError,list,fit.check(self.rows[:-1]+self.rows[:1]))
        self.assertTrue(all(r['status']=='MISSING' for r in fit.check(self.rows)))
        self.assertEqual(sum(r['thread']=='PA2.0' for r in fit.inventory()),10)
        self.assertEqual(sum(r['center_thread']=='PA3.0' for r in fit.retainers()),4)
    def test_rejection(self):
        def inspect(**args):
            rows=self.rows.copy()
            rows[0]={**rows[0],**args}
            return next(fit.check(rows))['status']
        self.assertEqual(inspect(actual_thread='PA2.0'),'MISMATCH')
        self.assertEqual(inspect(plug_seated='no'),'MISMATCH')
        self.assertEqual(inspect(head_od_max='4.1'),'MISMATCH')
        self.assertRaises(ValueError,inspect,head_od_max='nan')
        data=dict(lot='SYNTHETIC',actual_thread='M2.0',head_od_max='3.6',head_height_max='1.2',
                  plug_seated='yes',free_rotation='yes',thread_verified='yes',
                  **dict(zip(fit.mounts.FIELDS,['2.7','2','.1','.1','2','2','5','5','4','.2','6','6.05'])))
        self.assertEqual(inspect(**data),'REVIEW')
        self.assertEqual(inspect(**dict(data,usable_min='3')),'OUT_OF_BUDGET')
        self.assertEqual(inspect(**dict(data,thread_verified='')),'MISSING')

class Bench(unittest.TestCase):
    def test_coverage(self):
        from assess13 import blank,review
        d=[dict(joint='A',model='fixture',speed_rad_s=2.,peak_Nm=1.,rms_Nm=.4)]
        row=next(blank(d))
        self.assertEqual(next(review(d,[row]))['status'],'MISSING')
        row.update(lot='test',trace_id='synthetic',min_bus_V=12,max_case_C=45,speed_coverage_rad_s=2.1,
            min_available_Nm=1.1,continuous_Nm=.5,backlash_deg=.2,worst_delay_ms=25,
            both_directions='yes',load_cell_calibrated='yes')
        def check(**kw):return next(review(d,[dict(row,**kw)]))['status']
        self.assertEqual(check(),'REVIEW')
        self.assertEqual(check(min_available_Nm=1.),'SHORTFALL')
        self.assertEqual(check(continuous_Nm=.35),'SHORTFALL')
        self.assertEqual(check(speed_coverage_rad_s=1.9),'UNCOVERED')
        self.assertEqual(check(load_cell_calibrated='no'),'UNCOVERED')
        self.assertRaises(ValueError,check,min_available_Nm='nan')
        self.assertRaises(ValueError,list,review(d,[row,row]))
if __name__=='__main__':unittest.main()

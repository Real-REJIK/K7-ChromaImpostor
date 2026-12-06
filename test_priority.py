import unittest
from k7_sources import SourceManager
RED=[(255,0,0)]*6
GREEN=[(0,255,0)]*6
BLACK=[(0,0,0)]*6
class Feed:
    def __init__(self):self.studio_live=True;self.studio_reads=0;self.sdk_reads=0;self.sdk=None;self.decodes=0;self.studio_closes=0;self.sdk_closes=0
    def studio(self):return Studio(self)
    def mapping(self,name):return Mapping(self)
    def decode(self,raw,name):self.decodes+=1;return raw
class Studio:
    def __init__(self,f):self.f=f
    def read(self,t):self.f.studio_reads+=1;return self.f.studio_live,RED,''
    def close(self):self.f.studio_closes+=1
class Mapping:
    def __init__(self,f):self.f=f
    def snapshot(self):self.f.sdk_reads+=1;return self.f.sdk
    def close(self):self.f.sdk_closes+=1
class Tests(unittest.TestCase):
    def setUp(self):self.f=Feed();self.m=SourceManager(self.f.mapping,self.f.decode,self.f.studio)
    def poll(self,t,auto=True,watch=0,selected='Mousepad'):
        return self.m.read(t,selected,auto,.05,1.,.5,watch,5.,.25)
    def test_studio_retains_colors_sdk_preempts_and_returns(self):
        self.f.sdk=(1,1,7,RED);self.assertEqual(self.poll(0)[:3],('Studio',True,RED))
        self.f.sdk=(2,2,7,GREEN);self.assertEqual(self.poll(.51)[:3],('Mousepad',True,GREEN));base=self.f.studio_reads
        self.f.sdk=(3,3,7,BLACK);self.assertEqual(self.poll(.6)[:3],('Mousepad',True,BLACK));self.assertEqual(self.f.studio_reads,base)
        self.poll(2.2);self.assertEqual(self.f.studio_reads,base)
        self.assertEqual(self.poll(2.8)[:3],('Studio',True,RED))
        self.f.sdk=(4,4,7,GREEN);self.assertEqual(self.poll(3.4)[:3],('Mousepad',True,GREEN))
    def test_studio_low_rate_probe(self):
        self.f.sdk=(1,1,7,RED);self.poll(0)
        for i in range(1,201):self.poll(i*.05)
        self.assertLessEqual(self.f.sdk_reads,21);self.assertGreaterEqual(self.f.sdk_reads,15);self.assertEqual(self.f.decodes,1)
    def test_stale_map_refresh_keeps_baseline(self):
        self.f.sdk=(1,1,7,RED);self.poll(0)
        for i in range(1,8):self.poll(i*.51)
        self.f.sdk=(2,2,7,GREEN);self.assertEqual(self.poll(4.1)[:3],('Mousepad',True,GREEN))
    def test_sdk_static_black_with_advancing_tick_stays_active(self):
        self.f.sdk=(1,1,7,BLACK);self.poll(0);self.f.sdk=(2,2,7,BLACK);self.poll(.51);base=self.f.studio_reads
        for i in range(3,30):self.f.sdk=(i,i,7,BLACK);self.assertEqual(self.poll(i*.3)[:3],('Mousepad',True,BLACK))
        self.assertEqual(self.f.studio_reads,base)
    def test_manual_studio_zero_sdk_reads(self):
        self.poll(0,False,selected='Studio');self.poll(1,False,selected='Studio');self.assertEqual(self.f.sdk_reads,0)
    def test_manual_sdk_zero_studio_reads(self):
        self.poll(0,False);self.poll(1.1,False);self.assertEqual(self.f.studio_reads,0)
    def test_idle_search(self):
        self.f.studio_live=False;self.poll(0);base=(self.f.sdk_reads,self.f.studio_reads)
        for i in range(1,20):self.poll(i*.05)
        self.assertEqual((self.f.sdk_reads,self.f.studio_reads),base);self.poll(1.1);self.assertGreater(self.f.sdk_reads,base[0])
    def test_close_releases(self):
        self.poll(0);self.m.close();self.assertEqual(self.m.readers,{})
    def test_sdk_priority_on_restart(self):
        self.f.sdk=(1,1,7,GREEN);self.poll(0);self.f.sdk=(2,2,7,GREEN);self.poll(.51);self.m.close()
        self.f.sdk=(3,3,7,GREEN);self.poll(1);self.f.sdk=(4,4,7,GREEN);self.assertEqual(self.poll(1.51)[:3],('Mousepad',True,GREEN))
    def test_only_mode_closes_other_input(self):
        self.f.sdk=(1,1,7,RED);self.poll(0)
        self.assertIn('Mousepad',self.m.readers)
        self.poll(.1,False,selected='Studio')
        self.assertEqual(set(self.m.readers),{'Studio'});self.assertGreater(self.f.sdk_closes,0)
        n=self.f.sdk_reads
        for i in range(1,100):self.poll(.1+i*.25,False,selected='Studio')
        self.assertEqual(self.f.sdk_reads,n)
        self.poll(26,False,selected='Mousepad')
        self.assertEqual(set(self.m.readers),{'Mousepad'});self.assertGreater(self.f.studio_closes,0)
        n=self.f.studio_reads
        for i in range(1,100):self.poll(26+i*.25,False,selected='Mousepad')
        self.assertEqual(self.f.studio_reads,n)
    def test_studio_only_day_without_sdk(self):
        for t in range(86400):self.poll(t,False,selected='Studio')
        self.assertEqual(self.f.sdk_reads,0);self.assertEqual(set(self.m.readers),{'Studio'})
    def test_configurable_auto_probe(self):
        self.f.sdk=(1,1,7,RED);self.poll(0,watch=5.)
        baseline=self.f.sdk_reads
        for i in range(1,100):self.poll(i*.05,watch=5.)
        self.assertEqual(self.f.sdk_reads,baseline)
        self.f.sdk=(2,2,7,GREEN)
        self.assertEqual(self.poll(5.,watch=5.)[:3],('Mousepad',True,GREEN))
if __name__=='__main__':unittest.main(verbosity=2)

import importlib.util
from pathlib import Path
import unittest
from test_priority import Feed, RED, GREEN
from k7_sources import SourceManager
spec=importlib.util.spec_from_file_location('app', Path(__file__).with_name('K7_ChromaImpostor_0.30.0_beta.py'))
app=importlib.util.module_from_spec(spec);spec.loader.exec_module(app)

class DirectTests(unittest.TestCase):
    def test_six_independent_zones(self):
        cells=[(255,0,0),(0,128,0),(0,0,255),(255,255,0),(0,0,0),(255,255,255)]
        colors,levels=app.convert_studio(cells)
        self.assertEqual(colors,[(255,0,0),(0,255,0),(0,0,255),(255,255,0),(0,0,0),(255,255,255)])
        self.assertEqual(levels,[7,4,7,7,0,7])
        self.assertEqual(app.convert_studio(GREEN),(GREEN,[7]*6))
        self.assertEqual(app.convert_studio(RED),(RED,[7]*6))
        for z,c,l in zip(app.DEFAULT_ORDER,colors,levels):self.assertEqual(len(app.packet(z,c,l)),8)
    def test_profiles(self):
        cfg=app.settings({'method':'Stable','brightness':'Software Brightness','threshold':40})
        self.assertEqual(app.output_profile('Studio',cfg),('Direct',1,'Native Brightness'))
        for source in ('Keypad','Mousepad','ChromaLink','Ambient'):
            self.assertEqual(app.output_profile(source,cfg),('Stable',40,'Software Brightness'))
        cfg['studio_direct']=False
        self.assertEqual(app.output_profile('Studio',cfg),('Stable',40,'Software Brightness'))
        self.assertFalse(app.settings(cfg)['studio_direct'])
    def test_studio_interval(self):
        f=Feed();m=SourceManager(f.mapping,f.decode,f.studio)
        def read(t):return m.read(t,'Studio',False,.05,1.,.5,5.,5.,.25,.1)
        read(0);read(5.1);self.assertAlmostEqual(m.due,5.2)
        n=f.studio_reads;read(5.15);self.assertEqual(f.studio_reads,n)
        read(5.21);self.assertEqual(f.studio_reads,n+1);self.assertEqual(f.sdk_reads,0)
        self.assertAlmostEqual(m.due,5.31)
    def test_settings(self):
        self.assertEqual(app.settings()['studio_static_ms'],100)
        self.assertEqual(app.settings({'studio_static_ms':0})['studio_static_ms'],50)
        self.assertTrue(app.settings()['studio_direct'])
if __name__=='__main__':unittest.main()

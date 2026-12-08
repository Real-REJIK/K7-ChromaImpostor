import importlib.util
from pathlib import Path
import unittest
from test_priority import Feed, RED, GREEN
from k7_sources import SourceManager
spec=importlib.util.spec_from_file_location('app', Path(__file__).with_name('K7_ChromaImpostor_0.30.1_beta.py'))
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

class BrightnessLimitTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        from importlib.util import spec_from_file_location, module_from_spec
        p=Path(__file__).with_name('K7_ChromaImpostor_0.30.1_beta_NoAmbient.py')
        spec=spec_from_file_location('noambient_brightness',p)
        other=module_from_spec(spec);spec.loader.exec_module(other)
        cls.editions=(app,other)

    def test_config_and_all_native_levels(self):
        for a in self.editions:
            with self.subTest(edition=a.__file__):
                self.assertEqual(a.settings()['max_brightness'],100)
                self.assertEqual(a.settings({'max_brightness':-5})['max_brightness'],0)
                self.assertEqual(a.settings({'max_brightness':110})['max_brightness'],100)
                self.assertEqual(a.settings({'max_brightness':'bad'})['max_brightness'],100)
                self.assertEqual(a.settings(a.settings({'max_brightness':60}))['max_brightness'],60)
                self.assertEqual(a.brightness_ceiling(60),4)
                self.assertEqual(a.limit_output_levels(list(range(8)),60),[0,1,1,2,2,3,3,4])
                self.assertEqual(a.limit_output_levels(list(range(8)),100),list(range(8)))
                self.assertEqual(a.limit_output_levels(list(range(8)),0),[0]*8)
                old=-1
                for percent in range(101):
                    cap=a.brightness_ceiling(percent)
                    self.assertGreaterEqual(cap,old);old=cap
                    for level,limited in enumerate(a.limit_output_levels(list(range(8)),percent)):
                        self.assertLessEqual(limited,min(level,cap))
                        p=a.packet(9,(255,0,0),limited)
                        red_nibble=p[3]>>4
                        self.assertLessEqual((15-red_nibble)*100,15*percent)

    def test_all_brightness_modes_and_preview(self):
        for a in self.editions:
            red=[(255,0,0)]*6
            for mode in a.BRIGHTNESS_MODES:
                with self.subTest(edition=a.__file__,mode=mode):
                    out,lev=a.BrightnessOutput().frame(red,[7]*6,mode)
                    self.assertEqual(out,red)
                    self.assertEqual(a.limit_output_levels(lev,60),[4]*6)
                    self.assertEqual(a.preview_level(red[0],7,mode,60),4)
                    self.assertEqual(a.preview_color(red[0],7,mode,60),(146,0,0))
                    self.assertEqual(a.preview_color(red[0],7,mode,0),a.BLACK)
            # Software mode keeps its duty cycle, but every ON pulse uses the cap.
            mod=a.BrightnessOutput();on=0
            for _ in range(7):
                colors,levels=mod.frame(red,[3]*6,'Software Brightness')
                levels=a.limit_output_levels(levels,60)
                self.assertEqual(levels,[4]*6)
                on+=colors[0]!=a.BLACK
            self.assertEqual(on,3)

    def test_worker_actual_hid_reports_and_live_change(self):
        import time
        from unittest.mock import patch
        from contextlib import ExitStack
        for a in self.editions:
            with self.subTest(edition=a.__file__):
                class Reader:
                    due=probe_at=0.
                    def __init__(self,*args):pass
                    def read(self,*args):return ('Studio',True,[(255,0,0)]*6,'')
                    def close(self):pass
                class Device:
                    def __init__(self):self.reports=[]
                    def send_feature_report(self,p):self.reports.append(p);return len(p)
                    def close(self):pass
                d=Device()
                def wait_report(start,expected):
                    end=time.monotonic()+2
                    while time.monotonic()<end:
                        if expected in d.reports[start:]:return
                        time.sleep(.01)
                    self.fail('Missing HID report: '+expected.hex())
                with ExitStack() as stack:
                    for name,fn in [('SourceManager',Reader),('list_k7',lambda:[{'path':b'fake'}]),('process_names',lambda:[]),('open_k7',lambda path:d)]:
                        stack.enter_context(patch.object(a,name,fn))
                    cfg=a.settings({'source_mode':'Studio Only','max_brightness':60})
                    e=a.Engine(cfg)
                    try:
                        e.on(True)
                        z=cfg['orders'][a.profile_key('Studio',cfg['layouts']['Studio'])][0]
                        wait_report(0,a.packet(z,(255,0,0),4))
                        n=len(d.reports);e.configure(a.settings(dict(cfg,max_brightness=100)))
                        wait_report(n,a.packet(z,(255,0,0),7))
                        n=len(d.reports);e.configure(a.settings(dict(cfg,max_brightness=0)))
                        wait_report(n,a.packet(z,(255,0,0),0))
                        self.assertTrue(e.thread.is_alive())
                    finally:e.close()

if __name__=='__main__':unittest.main()


"""Exercise the worker of both shipped editions without Windows or hardware."""
import importlib.util
import time
import unittest
from pathlib import Path

ROOT=Path(__file__).resolve().parent

class ReleaseTests(unittest.TestCase):
    def test_both_demo_engines(self):
        for name in ('K7_ChromaImpostor_0.30.1_beta.py','K7_ChromaImpostor_0.30.1_beta_NoAmbient.py'):
            with self.subTest(name=name):
                spec=importlib.util.spec_from_file_location('release_'+name.replace('.','_'),ROOT/name)
                app=importlib.util.module_from_spec(spec);spec.loader.exec_module(app)
                self.assertTrue(callable(app.ReadMap));self.assertEqual((ROOT/name).read_bytes(),(ROOT/name).with_suffix('.pyw').read_bytes())
                if 'NoAmbient' in name:
                    self.assertFalse(hasattr(app,'AmbientCapture'));self.assertNotIn('Ambient',app.SOURCE_NAMES)
                engine=app.Engine(app.settings({'source_mode':'Studio Only'}),demo=True)
                try:
                    limit=time.monotonic()+2
                    while not engine.snapshot()['fresh'] and engine.thread.is_alive() and time.monotonic()<limit:time.sleep(.02)
                    self.assertTrue(engine.thread.is_alive());state=engine.snapshot();self.assertTrue(state['fresh']);self.assertEqual(state['source'],'Studio');self.assertEqual(len(state['cells']),6)
                    engine.configure(app.settings({'source_mode':'Visualizer Only','sdk_source':'Keypad'}))
                    limit=time.monotonic()+2
                    while engine.snapshot()['source']!='Keypad' and engine.thread.is_alive() and time.monotonic()<limit:time.sleep(.02)
                    self.assertTrue(engine.thread.is_alive());self.assertEqual(engine.snapshot()['source'],'Keypad')
                finally:engine.close()
                self.assertFalse(engine.thread.is_alive())
if __name__=='__main__':unittest.main()

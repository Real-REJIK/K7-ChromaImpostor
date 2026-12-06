"""Offline safety checks. No system changes, no live PowerShell, no PnPUtil."""
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch, call, Mock
from VirtualK7 import manage_driver as m

class SetupTests(unittest.TestCase):
    def test_payload(self):
        m.verify_payload(m.ROOT/'unsigned')
    def test_invalid_identifiers(self):
        self.assertTrue(m.valid_oem('oem30.inf'))
        self.assertFalse(m.valid_oem('oem30.inf /force'))
        self.assertFalse(m.valid_oem('..\\oem30.inf'))
        self.assertTrue(m.valid_thumb('A'*40))
        self.assertFalse(m.valid_thumb('*'))
    def test_unmanaged_no_change(self):
        with patch.object(m,'receipt',return_value=None), patch.object(m,'pnp') as pnp, patch.object(m,'delete_certificate') as cert:
            m.uninstall(); pnp.assert_not_called(); cert.assert_not_called()
    def test_existing_package_refuses_install(self):
        with patch.object(m,'receipt',return_value=None),patch.object(m,'matching_packages',return_value=['oem30.inf']),patch.object(m,'ps') as ps:
            with self.assertRaises(RuntimeError):m.install()
            ps.assert_not_called()
    def test_uninstall_order_and_scope(self):
        data={'thumb':'A'*40,'subject':'CN=VirtualK7 Local Test '+'a'*32,'packages':['oem30.inf'],'devices':['ROOT\\HIDCLASS\\0000'],'staging':True,'stage_confirmed':True}
        with tempfile.TemporaryDirectory() as tmp:
            inf=Path(tmp)/'INF';inf.mkdir();(inf/'oem30.inf').touch();(inf/'oem31.inf').touch()
            events=Mock()
            def remove(*args):
                events.pnp(*args)
                if args[0]=='/delete-driver':(inf/'oem30.inf').unlink()
            with patch.dict(m.os.environ,{'SystemRoot':tmp}),patch.object(m,'receipt',return_value=data),patch('builtins.input',return_value='YES'),patch.object(m,'matching_packages',side_effect=[['oem30.inf'],[]]),patch.object(m,'matching_devices',side_effect=[data['devices'],[]]),patch.object(m,'verify_owned_package',side_effect=lambda *a:events.verify(*a)),patch.object(m,'pnp',side_effect=remove),patch.object(m,'delete_certificate',side_effect=lambda *a:events.cert(*a)),patch.object(m,'forget',side_effect=events.forget):
                m.uninstall()
            self.assertEqual(events.mock_calls,[call.verify('oem30.inf',data),call.pnp('/remove-device',data['devices'][0]),call.pnp('/delete-driver','oem30.inf','/uninstall'),call.cert(data),call.forget()]);self.assertTrue((inf/'oem31.inf').exists())
    def test_unexpected_package_refuses_cleanup(self):
        data={'thumb':'A'*40,'packages':['oem30.inf'],'devices':[],'staging':True}
        with tempfile.TemporaryDirectory() as tmp,patch.dict(m.os.environ,{'SystemRoot':tmp}),patch.object(m,'receipt',return_value=data),patch('builtins.input',return_value='YES'),patch.object(m,'matching_packages',return_value=['oem99.inf']),patch.object(m,'pnp') as pnp,patch.object(m,'delete_certificate') as cert:
            with self.assertRaises(RuntimeError):m.uninstall()
            pnp.assert_not_called();cert.assert_not_called()
    def test_failure_retains_trust(self):
        data={'thumb':'A'*40,'packages':['oem30.inf'],'devices':['ROOT\\HIDCLASS\\0000'],'staging':True}
        with tempfile.TemporaryDirectory() as tmp:
            inf=Path(tmp)/'INF';inf.mkdir();(inf/'oem30.inf').touch()
            with patch.dict(m.os.environ,{'SystemRoot':tmp}),patch.object(m,'receipt',return_value=data),patch('builtins.input',return_value='YES'),patch.object(m,'matching_packages',return_value=['oem30.inf']),patch.object(m,'matching_devices',return_value=data['devices']),patch.object(m,'verify_owned_package'),patch.object(m,'pnp',side_effect=RuntimeError('busy')),patch.object(m,'delete_certificate') as cert,patch.object(m,'forget') as forget:
                with self.assertRaises(RuntimeError):m.uninstall()
                cert.assert_not_called();forget.assert_not_called()
if __name__=='__main__':unittest.main()

import unittest, tempfile, os
from pathlib import Path
from unittest.mock import MagicMock, patch
from automation import collect

class TestCollector(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.path = Path(self.tmp.name)/'known_hosts'
        self.path.write_text('fixture')
        self.env = patch.dict(os.environ, {'LAB_SSH_USER':'lab','LAB_SSH_PASSWORD':'fixture'})
        self.env.start(); self.addCleanup(self.env.stop)
        self.conn = MagicMock()
        self.session = self.conn.return_value.__enter__.return_value
        self.session.send_command.return_value = 'interface lo\n description lab'
    def run_collect(self, platform='linux'):
        return collect('localhost',2222,platform,self.path,connector=self.conn)
    def test_strict_host_key(self):
        self.run_collect(); self.assertTrue(self.conn.call_args.kwargs['ssh_strict'])
        self.assertEqual(self.conn.call_args.kwargs['alt_key_file'],str(self.path))
    def test_vendor_commands(self):
        for vendor in ('cisco_ios','arista_eos','linux'):
            self.run_collect(vendor)
        self.assertEqual(self.session.send_command.call_count,3)
    def test_no_config_leak(self):
        result=self.run_collect(); self.assertEqual(len(result['sha256']),64); self.assertNotIn('config',result)
    def test_unsupported(self):
        with self.assertRaises(ValueError): self.run_collect('other')
        self.conn.assert_not_called()
    def test_missing_host_key(self):
        self.path.unlink()
        with self.assertRaises(ValueError): self.run_collect()
    def test_empty_output(self):
        self.session.send_command.return_value=''
        with self.assertRaises(RuntimeError): self.run_collect()
    def test_connection_failure(self):
        self.conn.side_effect=TimeoutError()
        with self.assertRaises(TimeoutError): self.run_collect()

if __name__=='__main__': unittest.main()

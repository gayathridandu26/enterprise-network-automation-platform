import tempfile, unittest
from pathlib import Path
from generate_fixtures import generate
from network_audit import audit, digest, run
class AuditTests(unittest.TestCase):
    def test_audit_and_drift(self):
        with tempfile.TemporaryDirectory() as t:
            d=Path(t); generate(d/'fixtures',20)
            r=run(d/'fixtures',d/'out'); self.assertEqual(r['compliant'],18); self.assertEqual(r['drifted'],0)
            p=d/'fixtures/lab-router-001.cfg';p.write_text(p.read_text().replace('transport input ssh','transport input telnet'))
            r=run(d/'fixtures',d/'out');self.assertEqual(r['compliant'],17);self.assertEqual(r['drifted'],1)
    def test_normalization(self): self.assertEqual(digest('hostname x  \n! comment'),digest('hostname x\n'))
    def test_missing(self): self.assertFalse(any(audit('hostname x').values()))
    def test_invalid_config(self):
        with tempfile.TemporaryDirectory() as t:
            d=Path(t);generate(d/'f',1);(d/'f/bad.cfg').write_bytes(b'\xff');r=run(d/'f',d/'o');self.assertEqual(r['errors'],1);self.assertFalse((d/'o/baseline.json').exists())
    def test_mixed_transport(self): self.assertFalse(audit('line vty 0 4\n transport input ssh\nline vty 5 15\n transport input all\n')['ssh_only'])

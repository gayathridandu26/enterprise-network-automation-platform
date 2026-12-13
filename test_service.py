import os, tempfile, unittest
from pathlib import Path
from unittest.mock import patch
from fastapi.testclient import TestClient
from generate_fixtures import generate
from service import app

class ApiTests(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory(); self.addCleanup(self.temp.cleanup); p=Path(self.temp.name); self.fixtures=p/'f';generate(self.fixtures,10)
        self.env=patch.dict(os.environ,{'LAB_DB':str(p/'state.db'),'LAB_FIXTURES':str(self.fixtures),'LAB_OPERATOR_TOKEN':'o'*32,'LAB_REVIEWER_TOKEN':'r'*32});self.env.start();self.addCleanup(self.env.stop)
        self.client=TestClient(app);self.addCleanup(self.client.close);self.op={'Authorization':'Bearer '+'o'*32};self.rev={'Authorization':'Bearer '+'r'*32}
    def audit(self):
        r=self.client.post('/audits',headers=self.op);self.assertEqual(r.status_code,201,r.text);return r.json()
    def fix(self):
        p=self.fixtures/'lab-router-000.cfg';p.write_text(p.read_text()+'ntp server 192.0.2.60\n')
    def test_auth(self):
        self.assertEqual(self.client.post('/audits').status_code,401);self.assertEqual(self.client.post('/audits',headers=self.rev).status_code,403)
    def test_fail_closed(self):
        with patch.dict(os.environ,{'LAB_REVIEWER_TOKEN':'o'*32}): self.assertEqual(self.client.post('/audits',headers=self.op).status_code,503)
    def test_approval_and_drift(self):
        r=self.audit(); url='/baselines/'+r['id']+'/approve'; body={'reason':'approved lab baseline'}
        self.assertEqual(self.client.post(url,headers=self.rev,json=body).status_code,409)
        self.fix();r=self.audit();url='/baselines/'+r['id']+'/approve'
        self.assertEqual(self.client.post(url,headers=self.op,json=body).status_code,403)
        self.assertEqual(self.client.post(url,headers=self.rev,json=body).status_code,201)
        self.assertEqual(self.client.post(url,headers=self.rev,json=body).status_code,409)
        p=self.fixtures/'lab-router-001.cfg';p.write_text(p.read_text().replace('transport input ssh','transport input telnet'))
        p=self.fixtures/'lab-router-002.cfg';p.unlink();r=self.audit();self.assertEqual(r['drifted'],1);self.assertEqual(r['missing_devices'],['lab-router-002'])
        with TestClient(app) as other: self.assertEqual(other.get('/audits/'+r['id'],headers=self.rev).json(),r)
        self.assertIn('lab_audit_drifted 1',self.client.get('/metrics').text);self.assertEqual(len(self.client.get('/audit-log',headers=self.rev).json()),4)
    def test_fault_isolation(self):
        (self.fixtures/'bad.cfg').write_bytes(b'\xff');r=self.audit();self.assertEqual(r['errors'],1);self.assertEqual(r['devices'],11)
    def test_health(self): self.assertEqual(self.client.get('/health/ready').status_code,200)

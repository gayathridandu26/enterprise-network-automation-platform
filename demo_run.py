import json, os, tempfile, time, platform
from pathlib import Path
from unittest.mock import patch
from fastapi.testclient import TestClient
from generate_fixtures import generate
from service import app

def main():
    with tempfile.TemporaryDirectory() as temp:
        p=Path(temp);d=p/'fixtures';generate(d,250)
        with patch.dict(os.environ,{'LAB_DB':str(p/'service.db'),'LAB_FIXTURES':str(d),'LAB_OPERATOR_TOKEN':'o'*32,'LAB_REVIEWER_TOKEN':'r'*32}), TestClient(app) as client:
            op={'Authorization':'Bearer '+'o'*32};rev={'Authorization':'Bearer '+'r'*32}
            def audit():
                start=time.perf_counter();r=client.post('/audits',headers=op);r.raise_for_status();return r.json(),round((time.perf_counter()-start)*1000,2)
            initial,ms=audit()
            for f in d.glob('*.cfg'):
                s=f.read_text()
                if 'ntp server' not in s:f.write_text(s+'ntp server 192.0.2.60\n')
            good,_=audit();r=client.post('/baselines/'+good['id']+'/approve',headers=rev,json={'reason':'approved synthetic lab baseline'});r.raise_for_status()
            f=d/'lab-router-001.cfg';f.write_text(f.read_text().replace('transport input ssh','transport input telnet'))
            drift,drift_ms=audit();assert initial['compliant']==225 and drift['drifted']==1 and drift['compliant']==249
            result={'scope':'Synthetic configuration files; local in-process HTTP test client; single run, not network throughput','python':platform.python_version(),'devices':initial['devices'],'initial_compliant':initial['compliant'],'initial_violations':initial['devices']-initial['compliant'],'approved_baseline_devices':good['devices'],'drift_detected':drift['drifted'],'post_change_compliant':drift['compliant'],'initial_api_ms':ms,'drift_api_ms':drift_ms}
            Path('demo/summary.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result,indent=2))
if __name__=='__main__':main()

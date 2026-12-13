"""Requires a fresh disposable Compose stack with monitoring enabled."""
from smoke_common import compose, request, wait, tokens, prom_value, alert_state, write_evidence
API='http://127.0.0.1:8000'; PROM='http://127.0.0.1:9090'

def main():
    op, rev=tokens();wait('API readiness',lambda:request(API+'/health/ready')['status']=='ready')
    request(API+'/audit-log',expected=401);request(API+'/audit-log',op,expected=403)
    first=request(API+'/audits',op,{},201);assert first['devices']==250 and first['compliant']==225
    compose('exec','-T','api','python','-c',"from pathlib import Path; [(p.write_text(p.read_text()+'ntp server 192.0.2.60\\n')) for p in Path('fixtures').glob('*.cfg') if 'ntp server' not in p.read_text()]")
    good=request(API+'/audits',op,{},201);assert good['compliant']==250
    request(API+'/baselines/'+good['id']+'/approve',rev,{'reason':'disposable container lab baseline'},201)
    compose('exec','-T','api','python','-c',"from pathlib import Path; p=Path('fixtures/lab-router-001.cfg'); p.write_text(p.read_text().replace('transport input ssh','transport input telnet'))")
    drift=request(API+'/audits',op,{},201);assert drift['drifted']==1
    wait('Prometheus target up',lambda:prom_value(PROM,'up{job="network-lab"}',1))
    wait('drift metric scraped',lambda:prom_value(PROM,'lab_audit_drifted',1))
    wait('drift alert firing',lambda:alert_state(PROM,'LabFindingPresent',True))
    compose('restart','api');wait('API restarted',lambda:request(API+'/health/ready')['status']=='ready')
    assert request(API+'/audits/'+drift['id'],rev)==drift
    compose('exec','-T','api','python','-c',"from pathlib import Path; p=Path('fixtures/lab-router-001.cfg'); p.write_text(p.read_text().replace('transport input telnet','transport input ssh'))")
    fixed=request(API+'/audits',op,{},201);assert fixed['drifted']==0
    wait('drift metric cleared',lambda:prom_value(PROM,'lab_audit_drifted',0));wait('alert resolved',lambda:alert_state(PROM,'LabFindingPresent',False))
    write_evidence('deployment-smoke.json',{'status':'passed','scope':'fresh Docker Compose synthetic configuration lab','devices':250,'initial_compliant':225,'drift_detected':1,'persisted_after_restart':True,'prometheus_scrape':True,'alert_fired_and_resolved':True})
if __name__=='__main__':main()

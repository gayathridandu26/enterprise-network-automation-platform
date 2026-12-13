import json, os, subprocess, time
from pathlib import Path
from automation import collect

p=Path('known_hosts.lab')
# Trust anchor comes from the container we started, not an unauthenticated scan.
key=subprocess.check_output(['docker','exec','v7-router','cat','/etc/ssh/ssh_host_ed25519_key.pub'],text=True).strip()
p.write_text('[127.0.0.1]:2222 '+key+'\n')
for attempt in range(15):
    try:
        evidence=collect('127.0.0.1',2222,'linux',p)
        break
    except Exception:
        if attempt == 14: raise
        time.sleep(2)
print(json.dumps(evidence))
Path('output').mkdir(exist_ok=True)
Path('output/ssh-evidence.json').write_text(json.dumps(evidence,indent=2))

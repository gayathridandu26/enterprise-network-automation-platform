import os,secrets
from pathlib import Path
from cryptography.fernet import Fernet
p=Path('v6/.env')
if p.exists(): raise SystemExit('v6/.env already exists; reuse it or remove only for a fresh disposable lab')
values={k:secrets.token_hex(24) for k in ['V6_DB_PASSWORD','V6_REDIS_PASSWORD','V6_GRAFANA_PASSWORD']}
values['V6_KEY']=Fernet.generate_key().decode()
fd=os.open(p,os.O_WRONLY|os.O_CREAT|os.O_EXCL,0o600)
with os.fdopen(fd,'w') as f: f.write(''.join(f'{k}={v}\n' for k,v in values.items()))

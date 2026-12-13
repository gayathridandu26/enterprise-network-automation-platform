import argparse, hashlib, json, re, tempfile
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor

POLICIES = {
    'ssh_v2': r'^ip ssh version 2$',
    'ssh_only': r'^ transport input ssh$',
    'ntp': r'^ntp server \S+',
    'logging': r'^logging host \S+',
    'aaa': r'^aaa new-model$',
}

def normalize(text):
    return '\n'.join(line.rstrip() for line in text.splitlines() if line.strip() and not line.lstrip().startswith('!'))+'\n'

def digest(text):
    return hashlib.sha256(normalize(text).encode()).hexdigest()

def audit(text):
    text=normalize(text)
    checks={name:bool(re.search(pattern,text,re.M)) for name,pattern in POLICIES.items()}
    # Deny any explicit non-SSH VTY transport, even if another line permits SSH only.
    checks['ssh_only'] = checks['ssh_only'] and all(x.strip()=='ssh' for x in re.findall(r'^\s+transport input (.+)$',text,re.M))
    return checks

def atomic_write(path,text):
    path.parent.mkdir(parents=True,exist_ok=True)
    with tempfile.NamedTemporaryFile(mode='w',encoding='utf-8',dir=path.parent,delete=False) as f:
        f.write(text); temp=Path(f.name)
    temp.replace(path)

def collect(path,baseline):
    device=path.stem
    if not re.fullmatch(r'[a-zA-Z0-9_-]+',device):
        raise ValueError('Invalid device identifier')
    text=path.read_text(encoding='utf-8'); checks=audit(text); current=digest(text)
    return {'device':device,'sha256':current,'drift':None if device not in baseline else baseline[device]!=current,
            'compliant':all(checks.values()),'checks':checks}

def run(directory,output,workers=8):
    if not 1<=workers<=32: raise ValueError('workers must be 1-32')
    if not directory.is_dir(): raise ValueError('missing fixture directory')
    files=sorted(directory.glob('*.cfg'))
    if not files: raise ValueError('no fixtures')
    baseline_path=output/'baseline.json'
    baseline=json.loads(baseline_path.read_text()) if baseline_path.exists() else {}
    def safe(path):
        try: return collect(path,baseline)
        except (OSError,UnicodeError,ValueError) as e: return {'device':path.stem,'error':type(e).__name__}
    with ThreadPoolExecutor(max_workers=workers) as pool:
        rows=list(pool.map(safe,files))
    report={'devices':len(rows),'compliant':sum(r.get('compliant',False) for r in rows),'drifted':sum(r.get('drift') is True for r in rows),'errors':sum('error' in r for r in rows),'results':rows}
    atomic_write(output/'report.json',json.dumps(report,indent=2))
    if not baseline_path.exists() and not report['errors']:
        atomic_write(baseline_path,json.dumps({r['device']:r['sha256'] for r in rows},indent=2))
    return report

def main():
    p=argparse.ArgumentParser(description='Read-only audit of synthetic IOS-like configurations')
    p.add_argument('--fixtures',type=Path,default=Path('fixtures'));p.add_argument('--output',type=Path,default=Path('output'));p.add_argument('--workers',type=int,default=8)
    args=p.parse_args();r=run(args.fixtures,args.output,args.workers);print(json.dumps({k:v for k,v in r.items() if k!='results'},indent=2))
    raise SystemExit(1 if r['errors'] else 0)
if __name__=='__main__': main()

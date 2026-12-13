"""Exercise the actual V3 API on a disposable Kubernetes cluster."""
import concurrent.futures as cf
import json
import os
import secrets
import statistics
import subprocess
import time
import urllib.request
import urllib.error
from contextlib import contextmanager
from pathlib import Path

NS = 'network-lab'
BASE = 'http://127.0.0.1:18080'
OUT = Path('v8-output')


def k(*args):
    return subprocess.check_output(['kubectl', '-n', NS, *args], text=True).strip()


def request(path, token=None, method='GET'):
    headers = {'Authorization': 'Bearer ' + token} if token else {}
    req = urllib.request.Request(BASE + path, headers=headers, method=method)
    with urllib.request.urlopen(req, timeout=15) as response:
        return json.load(response)


@contextmanager
def forward():
    proc = subprocess.Popen(['kubectl', '-n', NS, 'port-forward', 'svc/audit-api', '18080:8000'], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    try:
        for _ in range(60):
            if proc.poll() is not None:
                raise RuntimeError('Port forwarding stopped')
            try:
                request('/health/ready')
                break
            except (OSError, urllib.error.URLError):
                time.sleep(1)
        else:
            raise RuntimeError('API not ready')
        yield
    finally:
        proc.terminate()
        proc.wait(timeout=10)


def rollout():
    k('rollout', 'status', 'deployment/audit-api', '--timeout=180s')


def pod_uid():
    pods = json.loads(k('get', 'pods', '-l', 'app=audit-api', '-o', 'json'))['items']
    ready = [p for p in pods if not p['metadata'].get('deletionTimestamp') and any(c['type']=='Ready' and c['status']=='True' for c in p.get('status', {}).get('conditions', []))]
    assert len(ready) == 1, 'Expected one ready pod'
    return ready[0]['metadata']['uid']


def main():
    OUT.mkdir(exist_ok=True)
    evidence = {}
    token = os.environ['LAB_OPERATOR_TOKEN']
    rollout()
    with forward():
        try:
            request('/audits', method='POST')
        except urllib.error.HTTPError as e:
            assert e.code == 401
        else:
            raise AssertionError('Unauthenticated audit accepted')
        report = request('/audits', token, 'POST')
        assert report['devices'] == 250 and report['errors'] == 0
        rid = report['id']
        def probe(_):
            t = time.monotonic()
            assert request('/health/ready')['status'] == 'ready'
            return (time.monotonic()-t)*1000
        with cf.ThreadPoolExecutor(max_workers=8) as pool:
            timings = sorted(pool.map(probe, range(100)))
        evidence['load'] = {'requests': len(timings), 'concurrency': 8, 'failures': 0, 'median_ms': statistics.median(timings), 'p95_ms': timings[94]}
    old = pod_uid()
    start = time.monotonic()
    k('delete', 'pod', '-l', 'app=audit-api', '--wait=true', '--timeout=120s')
    rollout()
    assert pod_uid() != old
    with forward():
        assert request('/audits/'+rid, token)['id'] == rid
    evidence['pod_recovery_seconds'] = round(time.monotonic()-start, 3)
    evidence['persistent_audit_after_recovery'] = True
    # A deliberate invalid image must fail readiness, then undo to the known-good revision.
    k('set', 'image', 'deployment/audit-api', 'api=network-audit:nonexistent')
    try:
        k('rollout', 'status', 'deployment/audit-api', '--timeout=25s')
    except subprocess.CalledProcessError:
        evidence['bad_release_rejected'] = True
    else:
        raise AssertionError('Invalid image unexpectedly became ready')
    k('rollout', 'undo', 'deployment/audit-api')
    rollout()
    with forward():
        assert request('/audits/'+rid, token)['id'] == rid
    evidence['rollback_and_persistence'] = True
    (OUT/'verification.json').write_text(json.dumps(evidence, indent=2))
    print(json.dumps(evidence, indent=2))


if __name__ == '__main__':
    main()

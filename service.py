import json, os, time, uuid
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
from fastapi import Depends, HTTPException
from fastapi.responses import PlainTextResponse

class PrometheusResponse(PlainTextResponse):
    media_type = "text/plain; version=0.0.4"
from pydantic import BaseModel, Field
from network_audit import collect
from service_common import db, role, require, audit_log, init_common, make_app

def init(c):
    init_common(c)
    c.execute("CREATE TABLE IF NOT EXISTS runs(id TEXT PRIMARY KEY, at REAL, baseline_id TEXT, report TEXT)")
    c.execute("CREATE TABLE IF NOT EXISTS baselines(id TEXT PRIMARY KEY, at REAL, hashes TEXT, source_run TEXT, reason TEXT)")
    c.execute("CREATE TABLE IF NOT EXISTS state(key TEXT PRIMARY KEY, value TEXT)")

app=make_app("Enterprise network compliance lab",init)

class Approval(BaseModel):
    reason: str = Field(min_length=8,max_length=500)

@app.post("/audits",status_code=201)
def run_audit(actor=Depends(role)):
    require(actor,"operator")
    directory=Path(os.getenv("LAB_FIXTURES","fixtures"))
    files=sorted(directory.glob("*.cfg"))
    if not files or len(files)>2000: raise HTTPException(422,"Expected 1–2000 fixture files")
    with db() as c:
        init(c)
        row=c.execute("SELECT b.id,b.hashes FROM baselines b JOIN state s ON b.id=s.value WHERE s.key='active_baseline'").fetchone()
    baseline=json.loads(row['hashes']) if row else {}
    def safe(p):
        try:
            if p.is_symlink() or p.stat().st_size>1_000_000: raise ValueError("invalid fixture")
            return collect(p,baseline)
        except (OSError,UnicodeError,ValueError) as e: return {"device":p.stem,"error":type(e).__name__}
    start=time.monotonic()
    with ThreadPoolExecutor(max_workers=8) as executor: results=list(executor.map(safe,files))
    rid=str(uuid.uuid4()); current={r['device'] for r in results}
    report={"id":rid,"devices":len(results),"compliant":sum(r.get('compliant',False) for r in results),"drifted":sum(r.get('drift') is True for r in results),"missing_devices":sorted(set(baseline)-current),"new_devices":sorted(current-set(baseline)) if row else [],"errors":sum('error' in r for r in results),"baseline_id":row['id'] if row else None,"duration_ms":round((time.monotonic()-start)*1000,3),"results":results}
    with db() as c:
        init(c);c.execute("INSERT INTO runs VALUES (?,?,?,?)",(rid,time.time(),report['baseline_id'],json.dumps(report)));audit_log(c,actor,"audit",rid)
    return report

@app.get("/audits/{run_id}")
def read_run(run_id:str, actor=Depends(role)):
    with db() as c:
        init(c);row=c.execute("SELECT report FROM runs WHERE id=?",(run_id,)).fetchone()
        if not row: raise HTTPException(404,"Unknown audit")
        return json.loads(row['report'])

@app.post("/baselines/{run_id}/approve",status_code=201)
def approve(run_id:str, payload:Approval, actor=Depends(role)):
    require(actor,"reviewer")
    with db() as c:
        init(c);c.execute("BEGIN IMMEDIATE")
        row=c.execute("SELECT report FROM runs WHERE id=?",(run_id,)).fetchone()
        if not row: raise HTTPException(404,"Unknown audit")
        report=json.loads(row['report'])
        active=c.execute("SELECT value FROM state WHERE key='active_baseline'").fetchone()
        if report['baseline_id'] != (active['value'] if active else None): raise HTTPException(409,"Stale audit; rerun first")
        if report['errors'] or report['missing_devices'] or report['compliant'] != report['devices']: raise HTTPException(409,"Baseline requires complete compliant collection")
        bid=str(uuid.uuid4()); hashes={r['device']:r['sha256'] for r in report['results']}
        c.execute("INSERT INTO baselines VALUES (?,?,?,?,?)",(bid,time.time(),json.dumps(hashes),run_id,payload.reason));c.execute("INSERT OR REPLACE INTO state VALUES ('active_baseline',?)",(bid,));audit_log(c,actor,"approve_baseline",bid)
    return {"baseline_id":bid,"devices":len(hashes)}

@app.get("/audit-log")
def logs(actor=Depends(role)):
    require(actor,"reviewer")
    with db() as c:
        init(c);return [dict(r) for r in c.execute("SELECT * FROM audit_log ORDER BY id DESC LIMIT 100")]

@app.get("/metrics",response_class=PrometheusResponse)
def metrics():
    with db() as c:
        init(c);count=c.execute("SELECT COUNT(*) FROM runs").fetchone()[0];row=c.execute("SELECT report FROM runs ORDER BY at DESC LIMIT 1").fetchone()
    report=json.loads(row['report']) if row else {}
    vals={"lab_audit_runs_total":count,"lab_audit_devices":report.get('devices',0),"lab_audit_errors":report.get('errors',0),"lab_audit_drifted":report.get('drifted',0)}
    return ''.join(f'{k} {v}\n' for k,v in vals.items())

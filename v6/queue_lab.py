"""Isolated lab queue; encrypted configuration payloads, at-least-once delivery."""
import os, json, time, uuid, hashlib
from cryptography.fernet import Fernet
from network_audit import audit, digest

STREAM='audit:jobs'; GROUP='audit-workers'

def encrypt(text,key): return Fernet(key).encrypt(text.encode()).decode()
def decrypt(token,key): return Fernet(key).decrypt(token.encode()).decode()
def result(text):
    checks=audit(text)
    return {'sha256':digest(text),'checks':checks,'compliant':all(checks.values())}

def connect():
    import psycopg, redis
    db=psycopg.connect(os.environ['V6_DATABASE_URL'],autocommit=True)
    r=redis.Redis.from_url(os.environ['V6_REDIS_URL'],decode_responses=True)
    return db,r

def initialize(db,r):
    db.execute('CREATE TABLE IF NOT EXISTS audit_jobs (id uuid PRIMARY KEY, ciphertext text NOT NULL, result jsonb NOT NULL, created_at timestamptz DEFAULT now())')
    try: r.xgroup_create(STREAM,GROUP,id='0',mkstream=True)
    except Exception as e:
        if 'BUSYGROUP' not in str(e): raise

def enqueue(r,text,key,job_id=None):
    job_id=job_id or str(uuid.uuid4()); uuid.UUID(job_id)
    r.xadd(STREAM,{'id':job_id,'ciphertext':encrypt(text,key)})
    return job_id

def process(db,r,msg_id,fields,key,ack=True):
    from psycopg.types.json import Jsonb
    job_id=str(uuid.UUID(fields['id'])); text=decrypt(fields['ciphertext'],key)
    computed=result(text)
    with db.transaction():
        db.execute('INSERT INTO audit_jobs(id,ciphertext,result) VALUES (%s,%s,%s) ON CONFLICT (id) DO NOTHING',(job_id,fields['ciphertext'],Jsonb(computed)))
        existing=db.execute('SELECT result FROM audit_jobs WHERE id=%s',(job_id,)).fetchone()[0]
        if existing['sha256']!=computed['sha256']: raise ValueError('job id reused with different content')
    if ack: r.xack(STREAM,GROUP,msg_id)
    return computed

def worker():
    from prometheus_client import start_http_server, Counter, Gauge
    db,r=connect(); initialize(db,r); key=os.environ['V6_KEY'].encode()
    completed=Counter('v6_audit_processed','Processed deliveries')
    failures=Counter('v6_audit_failures','Failed deliveries')
    stored=Gauge('v6_audit_stored','Unique audit jobs persisted')
    start_http_server(9100)
    consumer='worker-'+str(uuid.uuid4())
    while True:
        try:
            claimed=r.xautoclaim(STREAM,GROUP,consumer,min_idle_time=5000,start_id='0-0',count=10)[1]
            new=r.xreadgroup(GROUP,consumer,{STREAM:'>'},count=10,block=1000)
            for mid,fields in claimed+[m for _,messages in new for m in messages]:
                try: process(db,r,mid,fields,key); completed.inc()
                except Exception: failures.inc(); time.sleep(0.2)
            stored.set(db.execute('SELECT count(*) FROM audit_jobs').fetchone()[0])
        except Exception:
            failures.inc(); time.sleep(2)
            # Let the container supervisor restart on unavailable dependencies.
            raise

if __name__=='__main__': worker()

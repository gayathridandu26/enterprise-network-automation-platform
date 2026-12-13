import os,time,json,base64,subprocess,uuid
from pathlib import Path
from urllib.request import Request,urlopen
from v6.queue_lab import connect,initialize,enqueue,process,decrypt,encrypt,STREAM,GROUP

def eventually(fn,timeout=90):
    end=time.monotonic()+timeout
    while time.monotonic()<end:
        try:
            value=fn()
            if value: return value
        except Exception: pass
        time.sleep(1)
    raise AssertionError('condition not met before deadline')

def request(url,data=None,auth=None):
    headers={'Content-Type':'application/json'}
    if auth: headers['Authorization']='Basic '+base64.b64encode(auth.encode()).decode()
    with urlopen(Request(url,data=None if data is None else json.dumps(data).encode(),headers=headers),timeout=5) as r: return json.load(r)

def compose(*args): subprocess.run(['docker','compose','--env-file','v6/.env','-f','v6/compose.yaml',*args],check=True)

def main():
    env=dict(line.split('=',1) for line in Path('v6/.env').read_text().splitlines())
    os.environ.update(V6_DATABASE_URL=f"postgresql://audit:{env['V6_DB_PASSWORD']}@127.0.0.1:15432/audit",V6_REDIS_URL=f"redis://:{env['V6_REDIS_PASSWORD']}@127.0.0.1:16379/0")
    key=env['V6_KEY'].encode(); db,r=eventually(connect); initialize(db,r)
    text='hostname lab\nip ssh version 2\n transport input ssh\nntp server 192.0.2.1\nlogging host 192.0.2.2\naaa new-model'
    job=enqueue(r,text,key); enqueue(r,text,key,job)
    def row(): return db.execute('SELECT ciphertext,result FROM audit_jobs WHERE id=%s',(job,)).fetchone()
    cipher,res=eventually(row); assert decrypt(cipher,key)==text and res['compliant']; assert text not in cipher
    eventually(lambda: r.xpending(STREAM,GROUP)['pending']==0 and r.xinfo_groups(STREAM)[0]['lag']==0)
    assert db.execute('SELECT count(*) FROM audit_jobs WHERE id=%s',(job,)).fetchone()[0]==1
    # Deterministically simulate a worker dying after commit but before acknowledgement.
    compose('stop','worker'); orphan=enqueue(r,text,key)
    messages=r.xreadgroup(GROUP,'crashed-worker',{STREAM:'>'},count=1)
    mid,fields=messages[0][1][0]; assert fields['id']==orphan
    process(db,r,mid,fields,key,ack=False); assert r.xpending(STREAM,GROUP)['pending']==1
    compose('start','worker'); eventually(lambda:r.xpending(STREAM,GROUP)['pending']==0)
    assert db.execute('SELECT count(*) FROM audit_jobs WHERE id=%s',(orphan,)).fetchone()[0]==1
    compose('restart','postgres','redis'); db.close(); r.close(); db,r=eventually(connect)
    assert db.execute('SELECT count(*) FROM audit_jobs WHERE id IN (%s,%s)',(job,orphan)).fetchone()[0]==2
    def metric():
        data=request('http://127.0.0.1:19090/api/v1/query?query=v6_audit_stored')['data']['result']
        return data and float(data[0]['value'][1])>=2
    eventually(metric)
    auth='admin:'+env['V6_GRAFANA_PASSWORD']; base='http://127.0.0.1:13000'
    eventually(lambda:request(base+'/api/health',auth=auth)['database']=='ok')
    request(base+'/api/datasources',{'name':'V6 Prometheus','uid':'v6-prom','type':'prometheus','access':'proxy','url':'http://prometheus:9090'},auth)
    request(base+'/api/dashboards/db',{'dashboard':{'uid':'v6-audit','title':'Network audit worker operations','schemaVersion':39,'panels':[{'id':1,'type':'timeseries','title':'Unique stored audit jobs','datasource':{'type':'prometheus','uid':'v6-prom'},'gridPos':{'x':0,'y':0,'w':12,'h':8},'targets':[{'expr':'v6_audit_stored','refId':'A'}]},{'id':2,'type':'timeseries','title':'Failed deliveries','datasource':{'type':'prometheus','uid':'v6-prom'},'gridPos':{'x':12,'y':0,'w':12,'h':8},'targets':[{'expr':'v6_audit_failures_total','refId':'A'}]}]},'overwrite':True},auth)
    assert request(base+'/api/dashboards/uid/v6-audit',auth=auth)['dashboard']['uid']=='v6-audit'
    assert request(base+'/api/datasources/uid/v6-prom/health',auth=auth)['status']=='OK'
    report={'encrypted_backup_roundtrip':True,'duplicate_delivery_idempotent':True,'unacknowledged_delivery_recovered':True,'database_restart_persistence':True,'prometheus_metric_observed':True,'grafana_dashboard_and_datasource_verified':True,'scope':'disposable synthetic audit workload'}
    Path('output').mkdir(exist_ok=True); Path('output/v6-evidence.json').write_text(json.dumps(report,indent=2)); print(json.dumps(report,indent=2))
if __name__=='__main__': main()

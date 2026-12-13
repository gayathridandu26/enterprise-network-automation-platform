import json, time
from pathlib import Path
from router_change import LabRouter, execute, fingerprint

def main():
    router=LabRouter()
    for _ in range(30):
        try:
            router.snapshot()
            # Ensure the test interface is represented in running config.
            router.command('configure terminal','interface eth0','description lab_original')
            assert router.description()=='lab_original'
            break
        except Exception:
            time.sleep(2)
    else: raise RuntimeError('FRR lab not ready')
    before=fingerprint(router.snapshot())
    applied=execute(router,before,True,'lab_approved',lambda:True)
    assert applied['status']=='applied'
    rolled=execute(router,applied['after'],True,'lab_failed',lambda:False)
    assert rolled['status']=='rolled_back' and rolled['after']==applied['after']
    Path('output').mkdir(exist_ok=True)
    result={'scope':'Isolated FRRouting container; interface description only; deliberately failed postcheck','applied':applied,'rollback':rolled}
    Path('output/enterprise-router.json').write_text(json.dumps(result,indent=2))
    print(json.dumps(result,indent=2))
if __name__=='__main__':main()

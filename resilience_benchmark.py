import json, tempfile, time, statistics
from pathlib import Path
from generate_fixtures import generate
from network_audit import run

def main():
    with tempfile.TemporaryDirectory() as temp:
        root=Path(temp); fixtures=root/'fixtures';generate(fixtures,1000)
        timings=[]
        for _ in range(5):
            start=time.perf_counter(); result=run(fixtures,root/'reports',8);timings.append(round((time.perf_counter()-start)*1000,2))
            assert result['devices']==1000 and result['compliant']==900 and result['errors']==0
        (fixtures/'lab-router-001.cfg').write_text('hostname changed\n')
        drift=run(fixtures,root/'reports',8);assert drift['drifted']==1
        result={'scope':'1000 synthetic configuration files; local filesystem; not live device throughput','repetitions':5,'median_ms':statistics.median(timings),'max_ms':max(timings),'samples_ms':timings,'devices':1000,'initial_noncompliant':100,'drift_detected':1}
        Path('output').mkdir(exist_ok=True);Path('output/enterprise-benchmark.json').write_text(json.dumps(result,indent=2));print(json.dumps(result,indent=2))
if __name__=='__main__':main()

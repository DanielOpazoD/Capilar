"""Ejecuta el binario con rutas solamente. Las referencias se usan después en audit.py."""
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor,as_completed
import csv,subprocess,os,sys,json,time
binary='build/Pulp.app/Contents/MacOS/Pulp'
def files(g):
    if Path('build/'+g+'.list').is_file():
        return [Path(f) for f in Path('build/'+g+'.list').read_text().splitlines() if f.strip()]
    base=Path('build')
    with (base/(g+'.csv')).open() as f:
        return [base/g/(r['id']+'.mp4') for r in csv.DictReader(f)]
def batch(paths):
    run=subprocess.run([binary,*map(str,paths)],text=True,stdout=subprocess.PIPE,stderr=subprocess.PIPE)
    if run.returncode:raise RuntimeError((paths,run.returncode,run.stderr[:800]))
    rows=list(map(json.loads,run.stdout.splitlines()))
    assert [r['id'] for r in rows]==[p.stem for p in paths],rows
    return rows
def main(g):
    paths=files(g)
    if 'SUBSET' in os.environ:paths=paths[:int(os.environ['SUBSET'])]
    assert len(set(f.stem for f in paths))==len(paths) and all(f.is_file() for f in paths)
    start=time.time();rows={}
    with ThreadPoolExecutor(int(os.environ.get('THREADS',6))) as pool:
        bs=min(20,max(2,len(paths)//15))
        jobs=[pool.submit(batch,paths[j:j+bs]) for j in range(0,len(paths),bs)]
        for fut in as_completed(jobs):
            for r in fut.result():rows[r['id']]=r
            if len(rows)%(bs*5)==0 or len(rows)==len(paths):
                print(g,len(rows),round(time.time()-start,1),'mediciones',sum('seconds' in r for r in rows.values()),flush=True)
    dest=Path(os.environ.get('DEST','build'))/(g+'.jsonl')
    with dest.open('w') as stream:
        for p in paths:print(json.dumps(rows[p.stem],ensure_ascii=False,sort_keys=True),file=stream)
if __name__=='__main__':
    for g in sys.argv[1:]:main(g)

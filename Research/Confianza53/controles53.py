"""Programar los placebos de cada mano ya cerrada, sin releer resultados parciales para ajustar."""
from concurrent.futures import ProcessPoolExecutor,wait,FIRST_COMPLETED
import json,os,time
from banco53 import ROOT,BANK,save
from examen53 import ALL,path,sealed
from placebo53 import test
from preparar51 import pool_init

DEST = ROOT/'controles'

def run(work):
    tag,name,row = work
    fp = DEST/(row['key']+'.json')
    if fp.exists():
        assert json.loads(fp.read_text())['seal']==tag
        return
    obs = test((name,row))
    save(fp,dict(seal=tag,data=obs))

def main():
    tag = sealed()
    DEST.mkdir(exist_ok=True)
    jobs,checks,active = {},[],set()
    for name in ALL:
        jobs.update({s:name for s in BANK[name][1]})
    n = int(os.getenv('NCPU','6'))
    with ProcessPoolExecutor(n,initializer=pool_init) as pool:
        while jobs or active:
            for s in list(jobs):
                f = path(s)
                if not f.exists():
                    continue
                try:
                    packet = json.loads(f.read_text())
                except json.JSONDecodeError:
                    continue
                assert packet['seal']==tag
                name = jobs.pop(s)
                for r in packet['rows']:
                    if not r['diag']['wait']:
                        continue
                    checks.append(r['key'])
                    active.add(pool.submit(run,(tag,name,r)))
            if not active:
                time.sleep(3.)
                continue
            done,active = wait(active,timeout=3.,return_when=FIRST_COMPLETED)
            for task in done:
                task.result()
    assert tag==sealed()
    rows = [json.loads((DEST/(k+'.json')).read_text())['data'] for k in sorted(checks)]
    save(ROOT/'placebo.json',rows)
    print(len(rows),'videos con espera')

if __name__=='__main__':
    main()

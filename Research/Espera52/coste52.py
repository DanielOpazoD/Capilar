"""Coste exploratorio en un proceso con modelos en memoria, sin recuperar datos de la caché de mediciones."""
import json,time
import numpy as np
from candidato51 import run as prior
from candidato52 import run
from preparar51 import files,pool_init
from verificar52 import same,equivalent
from examen52 import sealed,results
from banco52 import BANK,ROOT,HERE,save

def main():
    pool_init()
    tag = sealed()
    rows = results('examen',tag)
    jobs = [rows[12*i+(i%12)] for i in range(48)]
    folder = BANK['examen'][0]
    sample = next(r for r in rows if r['diag']['route']=='aplazada')
    path = files(folder,sample)[0]
    readers = {'51':prior,'52':lambda f:run(f)[0]}
    for reader in readers.values():
        reader(path)
    trials = []
    for i,r in enumerate(jobs):
        path = files(folder,r)[0]
        elapsed = {}
        for k in (['51','52'] if i%2==0 else ['52','51']):
            t = time.perf_counter()
            p = readers[k](path)
            elapsed[k] = time.perf_counter()-t
            assert (same if k=='51' else equivalent)(r['predictions'][k]['value'],p)
        trials.append(dict(id=r['key'],fps=r['fps'],width=r['width'],duration=r['start']+10.,seconds=elapsed))
    assert sealed()==tag
    save(ROOT/'costes.json',trials)
    report = dict(n=len(trials),video_median=float(np.median([v['duration'] for v in trials])))
    for k in readers:
        t = np.array([v['seconds'][k] for v in trials])
        report[k] = dict(median=float(np.median(t)),p90=float(np.percentile(t,90)),total=float(t.sum()))
    (HERE/'datos'/'coste.json').write_text(json.dumps(report,indent=1)+'\n')
    print(report)

if __name__=='__main__':
    main()

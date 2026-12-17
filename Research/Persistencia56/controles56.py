"""Controles pareados de futuro congelado y trayectoria luminosa artificial."""
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import time,tempfile,os,json
import numpy as np
from banco56 import ROOT,HERE,BANK,EXAMS,pool_init,files,save
from examen56 import results,sealed
from placebo53 import disturbed,freeze
from candidato56 import first,analyze,SPACE,previous,eligible,run

def test(job):
    k,r,kind = job
    stamp = r['diag'].get('start')
    if kind=='ampliacion':
        # Interrumpir la recuperación programada antes de alcanzar su T90.
        stamp = np.floor((r['start']+.72*r['T'])*r['fps'])/r['fps']
    src = files(BANK[k][0],r)[0]
    before = bool(r['T'] and r['T']+r['start']<=stamp+1.e-7)
    out = dict(key=r['key'],bank=k,at=stamp,kind=kind,crossed=before)
    with tempfile.TemporaryDirectory() as tmp:
        a,b = [Path(tmp)/(name+'.avi') for name in ('congelado','destello')]
        freeze(src,a,stamp,r['fps'])
        disturbed(a,b,r,stamp)
        for name,path in [('fijo',a),('movil',b)]:
            e,d = run(path)
            if kind=='espera':
                assert d['wait']==r['diag']['wait'] and abs(d['start']-stamp)<1.e-6
            # La política solo agrega autorizaciones. Toda otra cifra tiene el
            # mismo instante de emisión que el control 55.
            out[name] = dict(actual=bool(e),anterior=bool(e and d['route']!='adicional 56'),
                        falso=bool(e and not before),nuevo=bool(e and not before and d['route']=='adicional 56'))
    return out

def main():
    stamp = sealed()
    rows = []
    with ProcessPoolExecutor(int(os.getenv('NCPU','4')),initializer=pool_init) as pool:
        for k in EXAMS:
            while not (ROOT/f'resultados-{k}.json').exists():
                time.sleep(2.)
            jobs = []
            for r in results(k,stamp):
                if r['diag']['wait']:
                    jobs.append((k,r,'espera'))
                if r['diag']['route']=='adicional 56' and r['T']:
                    jobs.append((k,r,'ampliacion'))
            rows.extend(pool.map(test,jobs))
            print(k,len(jobs),len(rows),flush=True)
    assert sealed()==stamp
    save(ROOT/'intervenciones.json',dict(seal=stamp,rows=rows))
    summary = {}
    for k in ('espera','ampliacion'):
        a = [r for r in rows if r['kind']==k]
        summary[k] = dict(n=len(a),previos=sum(r['crossed'] for r in a))
        for name in ('fijo','movil'):
            summary[k][name] = {m:sum(r[name][m] for r in a) for m in ('actual','anterior','falso','nuevo')}
    (HERE/'datos').mkdir(exist_ok=True)
    save(HERE/'datos/Intervenciones.json',summary)
    print(summary)

if __name__=='__main__':
    main()

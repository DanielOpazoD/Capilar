"""Reemplazar el futuro solicitado por cuadros congelados y por un destello móvil con ruido."""
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import tempfile,os,time,sys
from banco55 import ROOT,BANK,EXAMS,save
from preparar51 import pool_init,files
from examen55 import results,sealed
from placebo53 import disturbed,freeze
from candidato55 import analyze,first,SPACE,previous,decide

def test(job):
    name,r = job
    start = r['diag']['start']
    path = files(BANK[name][0],r)[0]
    out = dict(bank=name,key=r['key'],start=start,original=bool(r['predictions']['55']['value']),
               seen=bool(r['T'] and r['T']+r['start']<=start+1.e-7))
    with tempfile.TemporaryDirectory() as tmp:
        a,b = [Path(tmp)/(x+'.avi') for x in ('copias','brillo')]
        freeze(path,a,start,r['fps'])
        disturbed(a,b,r,start)
        for col,video in [('flat',a),('shine',b)]:
            m = analyze(video,SPACE)
            old,_ = previous(m)
            v,d = decide(first(video,m,SPACE))
            out['previous_'+col] = bool(old)
            assert d['wait']==r['diag']['wait'] and abs(d['start']-start)<1.e-6
            out[col] = bool(v)
            out['why_'+col] = d['why']
    return out

def main():
    seal = sealed()
    start = time.monotonic()
    with ProcessPoolExecutor(int(os.getenv('NCPU','5')),initializer=pool_init) as pool:
        rows = []
        for k in EXAMS:
            while not (ROOT/f'resultados-{k}.json').exists():
                time.sleep(1.)
            tasks = [(k,r) for r in results(k,seal) if r['diag']['wait']]
            for j,item in enumerate(pool.map(test,tasks),1):
                rows.append(item)
                if j%30==0 or j==len(tasks):
                    print(k,j,len(tasks),round(time.monotonic()-start,1),flush=True)
    assert seal==sealed()
    save(ROOT/'placebo.json',dict(seal=seal,rows=rows))
    print('parejas',len(rows),'cierres',sum(r['flat'] for r in rows),sum(r['shine'] for r in rows))

if __name__=='__main__':
    main()

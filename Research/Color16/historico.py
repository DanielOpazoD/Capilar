"""Obtener variables del binario en las lecturas históricas, agrupadas por escena."""
from concurrent.futures import ThreadPoolExecutor,as_completed
import json
import os
from pathlib import Path
import sys
import time

sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
from Research.Cobertura.evaluar import load, require
from Research.Pulp import run


def sources(root):
    for label,path,names in [
        ('15',root/'simulador15',('prueba','replica','largas','largas2','luces','pares','cruces')),
        ('14',root/'curvas14',('prueba','replica','cierre')),
        ('13',root/'sesgo13',('prueba','replica','cierre'))]:
        for g in names:
            d=path/g if label=='13' else path
            n='original' if label=='13' else g
            source={'15':'base','14':'test','13':'ref'}[label]
            labels=load(d/'build'/(n+'.csv'))
            for k,b in load(d/source/(n+'.jsonl')).items():
                a=labels[k]
                if a['registro']=='completo' and 'seconds' in b:
                    yield label+'_'+g,d/'build'/n/(k+'.mp4'),a,b


def scan(items):
    rows=run.batch([p for group,p,a,b in items])
    out=[]
    for (group,p,a,b),r in zip(items,rows):
        require(all(b[key]==r.get(key) for key in ['point','seconds','onset','end','lo','hi','state']),
                'Cambió una lectura anterior '+group+'/'+p.stem)
        out.append(dict(origen=group,lab=a,obs={k:v for k,v in r.items() if k!='coords'}))
    return out


def main(root,dest):
    paths=list(sources(root))
    start=time.monotonic()
    print(len(paths),'lecturas históricas',flush=True)
    with ThreadPoolExecutor(int(os.getenv('THREADS',6))) as pool,dest.open('x') as stream:
        jobs=[pool.submit(scan,paths[i:i+10]) for i in range(0,len(paths),10)]
        n=0
        for job in as_completed(jobs):
            for row in job.result():
                print(json.dumps(row,sort_keys=True),file=stream)
                n+=1
            stream.flush()
            if n%100==0 or n==len(paths):print(n,round(time.monotonic()-start),flush=True)


if __name__=='__main__':
    for var in ('CAPILAR_REFERENCE_215','CAPILAR_PAUSAS','EXPORT','SUBSET','PULP_DIAG'):
        os.environ.pop(var,None)
    os.environ.update(CAPILAR_AUDIT='1',CAPILAR_COLOR='1')
    run.binary=os.environ['BENCH']
    main(Path(sys.argv[1]),Path(sys.argv[2]))

"""Repetición directa en vídeos, con comparación de los campos anteriores de la app."""
import csv
from concurrent.futures import ThreadPoolExecutor
import json
import os
from pathlib import Path
import subprocess
import sys

from datos import records,require
from evaluar import MAIN,CLOSE,check_model,entry,METHODS
from confirmacion import NEW


def repeat(root,bench,name,policy,model):
    batch=list(records(root,name))
    chosen={}
    def add(row):chosen[row['lab']['id']]=row
    for row in batch:
        l,r=row['lab'],row['obs']
        if (l['registro']=='control' and 'seconds' in r) or entry(row,model)['via']:add(row)
    # Muestra predecible, independiente de la referencia programada.
    for sample in [lambda r:'reason' in r,lambda r:r.get('point'),
                   lambda r:r.get('point') is False]:
        for a in [r for r in batch if sample(r['obs'])][:4]:add(a)
    def run(keys):
        data=subprocess.run([str(bench),*[str(root/'build'/name/(k+'.mp4')) for k in keys]],
                            check=True,capture_output=True,text=True)
        observations=list(map(json.loads,data.stdout.splitlines()))
        require(len(observations)==len(keys),'Repetición incompleta')
        for k,r in zip(keys,observations):
            a=chosen[k]
            previous=a['obs']
            expect=entry(a,model)
            route=expect['via']
            available=route in policy['methods'] and (policy['mode']=='principal' or
                      (policy['mode']=='comparacion' and 5<=expect['cruce_interno']<=10))
            if available:
                require(r.pop('pointSupport')==route and abs(r.pop('pointScore')-expect['puntuacion'])<1e-9,
                        'No coincide el respaldo '+name+'/'+k)
                if policy['mode']=='principal':
                    require(r['point'] and not r['limits'] and previous['point'] is False,'Promoción incorrecta')
                    r.update(point=False,limits=[route])
            require(r==previous,'Cambió un campo de la medición '+name+'/'+k)
    keys=list(chosen)
    with ThreadPoolExecutor(int(os.getenv('THREADS','4'))) as pool:
        list(pool.map(run,[keys[i:i+4] for i in range(0,len(keys),4)]))
    return dict(archivos=len(chosen),propuestas=sum(bool(entry(r,model)['via']) for r in chosen.values()),
        controles_con_lectura=sum(a['lab']['registro']=='control' and 'seconds' in a['obs'] for a in chosen.values()),
        rechazos=sum('reason'in a['obs'] for a in chosen.values()))


def main(root,bench):
    model=check_model(root)
    policy=json.loads((root/'PointPolicy.json').read_text())
    os.environ.update(CAPILAR_COLOR='1',CAPILAR_AUDIT='1')
    for key in ['SUBSET','CAPILAR_PAUSAS','CAPILAR_REFERENCE_215','EXPORT','PULP_DIAG']:os.environ.pop(key,None)
    totals={}
    for g in (*MAIN,*CLOSE,*NEW,'destellos'):
        totals[g]=repeat(root,bench,g,policy,model)
        print(g,totals[g],flush=True)
    (root/'repeticion.json').write_text(json.dumps(totals,indent=2)+'\n')


if __name__=='__main__':main(Path(sys.argv[1]),Path(sys.argv[2]))

"""Medir tiempos alternando el orden y verificar identidad de cada archivo MP4."""
from collections import defaultdict
from hashlib import sha256
from pathlib import Path
from statistics import median
import json
import os
import time

import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
from Research.Factores15.escenas import bundle,generate,plan,require


def bench(limit=6):
    # Escoger seis pares antes de analizar ningún resultado.
    groups=[g for g in bundle(plan('cruces')) if len(g)==2]
    selected=[]
    for pair in groups:
        if not any(a.seed==pair[0][2].seed for a in selected):
            selected+= [item[2] for item in pair]
        if len(selected)==limit*2: break
    require(len(selected)==limit*2,'Pares insuficientes')
    times=defaultdict(list)
    expected=None
    for run,shared in enumerate([False,True,True,False,False,True]):
        name='tiempo'+str(run)
        tasks=[(name,i,a) for i,a in enumerate(selected)]
        start=time.monotonic()
        rows=generate(name,tasks,shared)
        elapsed=time.monotonic()-start
        times['compartido' if shared else 'separado'].append(elapsed)
        actual=[(r,sha256(Path('build',name,r['id']+'.mp4').read_bytes()).hexdigest()) for r in rows]
        if expected is None:expected=actual
        require(actual==expected,'Cambió el vídeo o la etiqueta')
    a,b=map(median,(times['separado'],times['compartido']))
    return dict(archivos_por_ronda=len(selected),hilos=int(os.environ['THREADS']),
                segundos=times,mediana_separado=a,mediana_compartido=b,ahorro=1-b/a)


if __name__=='__main__':
    os.environ.setdefault('THREADS','2')
    print(json.dumps(bench(),indent=2))

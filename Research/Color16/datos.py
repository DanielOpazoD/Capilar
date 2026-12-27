"""Se usa la etiqueta solo después de que el binario cierra la medición."""
from dataclasses import dataclass
from pathlib import Path
import hashlib
import math
import json
import sys

import numpy as np

sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
from Research.Cobertura.evaluar import require, load
from Research.Color16.series import design, verify
from Research.Color16.refuerzo import extra


@dataclass
class Example:
    key:str
    seed:int
    t:float
    ref:float
    start:float
    raw:dict
    lab:dict

    @property
    def stable(self):
        return self.raw['state']=='estable'

    @property
    def y(self):
        return math.log(self.ref/self.t)

    @property
    def x(self):
        return self.raw.get('colorFeatures')

    @property
    def base(self):
        return (self.raw['lo'],self.raw['hi'])


def sample(group,a,b):
    require(a['registro']=='completo' and b['id']==a['id'] and 'seconds' in b,'Sin lectura completa')
    fps=float(a['fps'])
    release=float(a['release'])
    start=math.ceil(fps*release)/fps
    ref=float(a['t90'])+release-start
    require(abs(start-release-(1-float(a['phase']))/fps)<1e-7 and ref>0,'Reloj')
    t=b['seconds']
    require(0<=b['lo']<=t<=b['hi'] and abs(t+b['onset']-b['end'])<1e-7,'Cruce')
    v=b.get('colorFeatures')
    if v is not None:
        require(len(v)==43 and all(math.isfinite(n) for n in v),'Vector inválido')
    return Example(group+'/'+b['id'],int(a['seed']),t,ref,start,b,a)


def training(path):
    with path.open() as f:
        rows=[sample(r['origen'],r['lab'],r['obs']) for r in map(json.loads,f)]
    require(len({s.key for s in rows})==len(rows),'ID repetido')
    require(verify().isdisjoint(s.seed for s in rows),'Fuga de escenas')
    return sorted(rows,key=lambda s:s.key)


def panel(root,name,folder='base'):
    lab=load(root/'build'/(name+'.csv'))
    predictions=load(root/folder/(name+'.jsonl'))
    tasks=extra() if name=="refuerzo" else design(name)
    require(len(tasks)==len(lab) and lab.keys()==predictions.keys(),'Lote incompleto')
    samples=[]
    for _,i,a in tasks:
        k=f'{i:04d}'
        l,b=lab[k],predictions[k]
        require(int(l['seed'])==a.seed and a.kind==l['registro'] and a.duration==float(l['t90'] or 0)
                and a.operator==l['operator'] and a.spot==l['brillo'] and a.family==l['familia']
                and a.site==l['scene'] and a.variant==l['variante'],'Etiqueta distinta del plan')
        require(('reason' in b)!=('seconds' in b),'Salida incompleta')
        if a.kind=='completo' and 'seconds' in b:
            samples.append(sample(name,l,b))
    return samples,lab,predictions


def score(bounds,ref):
    lo,hi=bounds
    return hi-lo+40*max(lo-ref,ref-hi,0.0)


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def describe(samples,bounds):
    if not samples:return dict(n=0)
    require(len(samples)==len(bounds),'Tamaño de grupo')
    n=len(samples)
    width=[hi-lo for lo,hi in bounds]
    misses=sum(not lo<=s.ref<=hi for s,(lo,hi) in zip(samples,bounds))
    return dict(n=n,fuera=misses,dentro=n-misses,cobertura=(n-misses)/n,
                cortos=sum(s.ref>hi for s,(lo,hi) in zip(samples,bounds)),
                largos=sum(s.ref<lo for s,(lo,hi) in zip(samples,bounds)),
                ancho_medio=float(np.mean(width)),mediana=float(np.median(width)),
                perdida=float(np.mean([score(b,s.ref) for s,b in zip(samples,bounds)])))

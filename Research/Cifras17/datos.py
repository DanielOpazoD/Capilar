"""Referencias del simulador y variables históricas. El motor no recibe etiquetas."""
from collections import Counter
import gzip
import json
from pathlib import Path
import math
import sys

from series import require,design,SEEDS
from Research.Cobertura.evaluar import load
from Research.Sesgo13.evaluar import outside,visible
from Research.Color16.series import design as old_design

HERE=Path(__file__).resolve().parent
PACK=HERE/'desarrollo16.jsonl.gz'
OLD=HERE.parent/'Color16'/'historico.jsonl.gz'
SOURCES=('calibracion','refuerzo','prueba','replica','largas','reflejos')
KEEP='seconds colorFeatures state onset end follow following needed locked point limits longest gap shift glareVotes spatial rest optical localConflict localGreen freshLeft freshRight localHold fit power rescued reps fitReps reason'.split()
LABELS='id seed registro release fps t90 operator scene familia brillo luz'.split()


def records(root,name,*,historical=False):
    labels=load(root/'build'/(name+'.csv'))
    raw=load(root/'base'/(name+'.jsonl'))
    require(labels.keys()==raw.keys(),'Faltan resultados')
    if name in SEEDS and not historical:
        tasks=design(name)
        require(len(tasks)==len(labels),'Lote incompleto')
        for _,i,a in tasks:
            v=labels[f'{i:04d}']
            require(int(v['seed'])==a.seed and v['registro']==a.kind and v['scene']==a.site
                    and float(v['t90'] or 0)==a.duration and v['operator']==a.operator
                    and v['familia']==a.family and v['brillo']==a.spot,'Etiquetas no planificadas')
    for k,v in sorted(labels.items()):
        yield dict(origen=name,lab=v,obs=raw[k])


def pack(root):
    from Research.Color16.refuerzo import extra
    result=[]
    for name in SOURCES:
        tasks=extra() if name=='refuerzo' else old_design(name)
        rows=list(records(root,name,historical=True))
        require(len(rows)==len(tasks),'Cantidad')
        for (_,i,a),row in zip(tasks,rows):
            l,r=row['lab'],row['obs']
            require(l['id']==f'{i:04d}' and int(l['seed'])==a.seed and l['registro']==a.kind
                    and float(l['t90'] or 0)==a.duration,'Solo se admiten las escenas sintéticas')
            if name in SOURCES[:2] and 'seconds' not in r:continue
            subset=dict(origen=name,lab={k:l[k] for k in LABELS},obs={k:r[k] for k in KEEP if k in r})
            result.append(json.dumps(subset,separators=(',',':'),sort_keys=True,allow_nan=False))
    PACK.write_bytes(gzip.compress(('\n'.join(result)+'\n').encode(),mtime=0))


def archived(path):
    with gzip.open(path,'rt') as f:yield from map(json.loads,f)


def reference(l):
    fps=float(l['fps'])
    t=float(l['release'])
    return float(l['t90'])+t-math.ceil(t*fps)/fps


def training():
    previous=list(archived(OLD))
    more=list(archived(PACK))
    require(len(previous)==2194 and len(more)==3089,'Histórico incompleto')
    train=previous+[r for r in more if r['origen'] in SOURCES[:2]]
    dev=[r for r in more if r['origen'] in SOURCES[2:]]
    seeds={int(r['lab']['seed']) for r in train}
    check={int(r['lab']['seed']) for r in dev}
    other={a.seed for group in SEEDS for _,_,a in design(group)}
    require(seeds.isdisjoint(check) and (seeds|check).isdisjoint(other),'Semilla compartida')
    return sorted(train,key=lambda r:(r['origen'],r['lab']['id'])),dev


def diagnosis(dev):
    pool=[r for r in dev if r['origen'] in ('prueba','replica') and r['lab']['registro']=='completo']
    denied=Counter();limited=Counter();hits=Counter();counts=Counter()
    for row in pool:
        l,r=row['lab'],row['obs']
        if 'reason' in r:
            denied[r['reason']]+=1
            continue
        ok=not outside(r['seconds'],reference(l))
        if r['point']:counts['cifras']+=1;counts['aciertos']+=ok;continue
        key=' + '.join(r['limits'])
        limited[key]+=1
        hits[key]+=ok
        counts['solo_intervalo']+=1
        counts['en_margen_sin_cifra']+=ok
        counts[r['state']]+=1
        counts['con_desacuerdo']+=int('cruce_y_ajuste' in r['limits'])
        counts['con_repeticion']+=int('color_repetido' in r['limits'])
    require(len(pool)==960 and sum(denied.values())==628 and sum(limited.values())==308
            and counts['cifras']==24,'Se alteró la referencia original')
    return dict(resumen=counts,rechazos=dict(denied.most_common()),
                intervalos={k:[n,hits[k]] for k,n in limited.most_common()})


if __name__=='__main__':
    pack(Path(sys.argv[1]))
    rows,dev=training()
    print(len(rows),len(dev),diagnosis(dev)['resumen'])

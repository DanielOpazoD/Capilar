"""Comparación por grupos en datos de desarrollo, sin leer la calibración final."""
from collections import defaultdict
import json
from pathlib import Path
import sys

from datos import training,describe,require
from modelo import calibrate,fit,interval,SETS,forest


def run(rows):
    full=[r for r in rows if r.x is not None]
    models=defaultdict(list)
    test=[]
    def partition(s):
        # Un mismo dedo, incluidas todas sus variantes, queda en un único grupo.
        import hashlib
        return int(hashlib.sha256(str(s.seed).encode()).hexdigest()[:8],16)%5
    for fold in range(5):
        reserved=(fold+1)%5
        learn=[s for s in full if partition(s) not in (fold,reserved)]
        calib=[s for s in full if partition(s)==reserved]
        # Una sola variante por semilla. No se escoge por error ni por cobertura.
        calib=list({s.seed:s for s in calib}.values())
        val=[s for s in full if partition(s)==fold]
        test.extend(val)
        models['anterior'].extend([s.base for s in val])
        for name,count in SETS.items():
            for algo,trainer in [('gradiente',fit),('bosque',forest)]:
                model=calibrate(trainer(learn,count),calib)
                models[algo+'_'+name].extend(interval(model,s) for s in val)
    require(len(test)==len(full),'Faltan ejemplos')
    groups={'todos':lambda x:True,'estable':lambda x:x.stable,'sin_meseta':lambda x:not x.stable,
            'intervalos':lambda x:not x.raw['point'],'reflejo':lambda x:x.lab.get('brillo')=='fijo'}
    result={}
    for group,condition in groups.items():
        subset=[s for s in test if condition(s)]
        result[group]={name:describe(subset,[b for b,s in zip(bounds,test) if condition(s)]) for name,bounds in models.items()}
    return result


if __name__=='__main__':
    data=training(Path(sys.argv[1]))
    metrics=run(data)
    Path(sys.argv[2]).write_text(json.dumps(metrics,indent=2)+'\n')
    for key,group in metrics.items():
        print(key,group['anterior']['n'])
        for name,v in group.items():
            if v['n']:print(name,*[round(v[m],3) for m in ('cobertura','mediana','ancho_medio','perdida')])

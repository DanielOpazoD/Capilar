"""Unir mediciones por huella. Las etiquetas sólo entran después de la inferencia."""
from pathlib import Path
import json
import sys
import numpy as np
from evaluar26 import read
from banco28 import SETS

DEV26={'cruzados':1680,'auditoria':1440}
DEV27={'reto':720,'visibilidad':720}
DEV=tuple(DEV26)+tuple(DEV27)
TOTAL={**DEV26,**DEV27,**{s:n*m for s,(_,n,m) in SETS.items()}}


def source(h,z,s):
    if s in DEV26:
        return z.parent/'r26'
    if s in DEV27:
        return z
    return h


def features(h,s):
    with np.load(h/(s+'-luz.npz')) as f:
        x=f['x']
        keys=f['keys'].tolist()
        hashes=f['hashes'].tolist()
    if len(keys)!=len(set(keys)) or len(hashes)!=len(keys) or x.shape!=(len(keys),594) or not np.isfinite(x).all():
        raise ValueError('Archivo de óptica inconsistente')
    return keys,hashes,x


def read_rows(h,z,s):
    rows=read(source(h,z,s)/s/'truth.jsonl',TOTAL[s])
    p=read(h/(s+'-expertos.jsonl'),TOTAL[s])
    for k,r in rows.items():
        if r['hash']!=p[k]['hash']:
            raise ValueError('Lectura que no corresponde')
        r['p']=p[k]
    return list(rows.values())


def baseline(h,z,s):
    from combinar27 import decision,features as previous
    if s in DEV26:
        params=json.loads((z/'mezcla.json').read_text())
        data=previous(z,z.parent/'r26',s)
        for p in data.values():
            decision(p,params)
        return data
    return read(source(h,z,s)/s/'pred27.jsonl',TOTAL[s])


def run(h,z,s):
    import torch,joblib
    from expertos28 import bundle,predict
    from detector28 import light_score
    torch.set_num_threads(3)
    keys,hashes,x=features(h,s)
    base=baseline(h,z,s)
    out={k:{name:p[name] for name in ('key','hash','combined','dual','plain','prior','x','spread','noShaft')
            if name in p} for k,p in base.items()}
    signals=light_score(joblib.load(h/'reloj.joblib'),x)
    path=(h if s in SETS else z)/(s+'.npz')
    with np.load(path) as f:
        if not np.array_equal(keys,f['keys']) or not np.array_equal(hashes,f['hashes']):
            raise ValueError('Registros desalineados')
        plain=predict(bundle(h,'plain'),f['plain'])[0]
        shaft=predict(bundle(h,'x'),f['x'])[0]
    for i,k in enumerate(keys):
        p=out[k]
        if p['hash']!=hashes[i]:
            raise ValueError('Huella cambiada')
        p.update(clock=float(signals[i]),pulp=float(plain[:,i].mean()),joint=float(shaft[:,i].mean()),
                 sdP=float(plain[:,i].std()),sdS=float(shaft[:,i].std()))
    if any('combined' in p and 'clock' not in p for p in out.values()):
        raise ValueError('Lectura sin verificación')
    with (h/(s+'-expertos.jsonl')).open('x') as f:
        for p in out.values():
            print(json.dumps(p,allow_nan=False),file=f)
    print(s,len(out),len(keys),flush=True)


if __name__=='__main__':
    for s in sys.argv[3:]:
        run(Path(sys.argv[1]),Path(sys.argv[2]),s)

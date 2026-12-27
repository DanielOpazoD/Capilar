"""Verificación de los bancos y datos específicos del nuevo reloj."""
from hashlib import sha256
from pathlib import Path
import sys
import json
import numpy as np
from datos30 import load,records,labels
from evaluar26 import read
from senal30 import TRAIN,AXIS
from banco31 import DEV,EXAM,NAMES,total,design
import banco30


def verify_digest(root,path):
    for line in path.read_text().splitlines():
        value,name=line.split()
        if sha256((root/name).read_bytes()).hexdigest()!=value:
            raise ValueError('Modelo o calibración alterado '+name)


def verify(d,b):
    seeds=set()
    keys=set()
    hashes=set()
    noise=set()
    for folder in [*(b.parent/f'r{i}' for i in range(26,30)),b,b.parent/'r30b']:
        for f in folder.glob('*/truth.jsonl'):
            with f.open() as stream:
                for row in map(json.loads,stream):
                    seeds.add(row['cfg']['seed'])
                    keys.add(row['key'])
                    hashes.add(row.get('hash'))
                    noise.add(row.get('noiseSeed'))
    result={}
    for s in NAMES:
        truth=read(d/s/'truth.jsonl',total(s))
        expected={r['key']:r for r in design(s)}
        if truth.keys()!=expected.keys():
            raise ValueError('Diseño alterado en '+s)
        if s in DEV:
            name=DEV[s][0]
            _,n,m=banco30.SETS[name]
            src=read(b/name/'truth.jsonl',n*m)
            n=DEV[s][-1]
        else:
            src=truth
            n=EXAM[s][2]
        families={}
        counts=dict(n=len(truth),families=n,signals=0,slow=0,controls=0,repeats=0,pairedSignals=0)
        for key,r in truth.items():
            if any(r[k]!=v for k,v in expected[key].items()):
                raise ValueError('Intervención cambiada '+key)
            seed=r['cfg']['seed']
            if families.setdefault(r['group'],seed)!=seed:
                raise ValueError('Cambio de anatomía dentro de una familia')
            if key in keys or r['noiseSeed'] in noise or r['hash'] in hashes:
                raise ValueError('Repetición accidental de clave, ruido o archivo')
            keys.add(key)
            noise.add(r['noiseSeed'])
            hashes.add(r['hash'])
            if sha256((d/s/'clips'/(key+'.mp4')).read_bytes()).hexdigest()!=r['hash']:
                raise ValueError('Huella incorrecta '+key)
            with np.load(d/s/'cache'/(key+'.npz')) as f:
                if str(f['digest'])!=r['hash']:
                    raise ValueError('Observación no emparejada')
            if 'original' in r:
                a=src[r['original']]
                if (a['noiseSeed']==r['noiseSeed'] or 'original' in a or
                    {k:v for k,v in r.items() if k not in ('key','hash','original','noiseSeed')}!=
                    {k:v for k,v in a.items() if k not in ('key','hash','noiseSeed')}):
                    raise ValueError('Las réplicas varían en más factores')
                counts['repeats']+=1
                counts['pairedSignals']+=int(not r['control'])
            elif r['control']:
                counts['controls']+=1
            else:
                counts['signals']+=1
                t=r['cfg']['t90']
                counts['slow']+=int(t>=6.)
                if s!='habitual31':
                    if abs(banco30.deficit(t,r)-.1)>1.e-7 or not banco30.deficit(t-.01,r)>.1>banco30.deficit(t+.01,r):
                        raise ValueError('Corte temporal incorrecto')
        if len(families)!=n or len(set(families.values()))!=n:
            raise ValueError('Número de familias incorrecto')
        if s not in DEV:
            if seeds.intersection(families.values()):
                raise ValueError('Escena repetida en el examen')
            seeds.update(families.values())
        if s=='final31':
            for i in families:
                g=[r for r in truth.values() if r['group']==i and not r['control'] and 'original' not in r]
                if len(g)!=6 or any(r['truthXY']!=g[0]['truthXY'] or r['onset']!=g[0]['onset'] for r in g):
                    raise ValueError('Trayectorias no comparables')
                for sec in np.linspace(0,g[0]['knot'],24):
                    if np.ptp([banco30.deficit(sec,r) for r in g])>1.e-8:
                        raise ValueError('El inicio de la curva cambia')
        result[s]=counts
        print(s,counts,flush=True)
    return result


def material(root,s):
    if s in NAMES:
        n=total(s)
    elif s in ('elige30','cal30'):
        _,a,c=banco30.SETS[s]
        n=a*c
    else:
        raise ValueError('No es un banco de la ronda')
    truth=read(root/s/'truth.jsonl',n)
    ids,hashes,x=load(root,s)
    if any(truth[k]['hash']!=h for k,h in zip(ids,hashes,strict=True)):
        raise ValueError('Serie incompatible')
    return truth,ids,x


def training(b,d):
    # Los controles siguen a cargo del detector congelado de 30.
    index={}
    groups={}
    xs=[]
    ys=[]
    same=[]
    for s in TRAIN:
        rows,x=records(b,s)
        keep=[i for i,r in enumerate(rows) if not r['control']]
        xs.append(x[keep])
        for i in keep:
            r=rows[i]
            if r['key'] in index:
                raise ValueError('Registro repetido')
            index[r['key']]=len(ys)
            groups.setdefault((s,r['group']),[]).append(len(ys))
            ys.append(labels(r))
            same.append(r.get('shared',False))
    truth,ids,copies=material(d,'pares31')
    a=[(index[truth[k]['original']],i) for i,k in enumerate(ids) if truth[k]['original'] in index]
    # Se conserva el número de observaciones originales. Cada copia tiene un
    # puente a su original y se añade al lote sólo para medir la diferencia.
    ix,j=map(np.asarray,zip(*a,strict=True))
    if len(set(ix))!=len(ix):
        raise ValueError('Original repetido')
    for original,copy in a:
        if truth[ids[copy]]['cfg']['t90']!=ys[original][0]:
            raise ValueError('Tiempo diferente en una réplica')
    y,curve=zip(*ys,strict=True)
    return (np.concatenate(xs),np.asarray(y,'f'),np.asarray(curve,'f'),list(groups.values()),
            np.asarray(same),ix,copies[j])


if __name__=='__main__':
    d,b=map(Path,sys.argv[1:3])
    report=verify(d,b)
    (d/'identidad.json').write_text(json.dumps(report,indent=2)+'\n')

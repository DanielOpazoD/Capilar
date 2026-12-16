"""Cambiar sólo el color de referencia de los mismos MP4. El detector ve 14 s."""
import csv
from hashlib import sha256
import json
from pathlib import Path
import sys
import numpy as np
import torch
from seguimiento31 import NAME,SIZE,design
from banco31 import NAMES
from datos31 import verify_digest
from evaluar26 import read
from evaluar30 import describe
from evaluar31 import compare,boot,ci
from predecir31 import capture,combine,parameters

METHODS=('r30_14','r30_24','r31_14','r31_24')


def verify(d,b):
    seeds=set()
    hashes=set()
    keys=set()
    noise=set()
    for folder in [*(b.parent/f'r{i}' for i in range(26,30)),b,b.parent/'r30b',d]:
        for f in folder.glob('*/truth.jsonl'):
            if f.parent==d/NAME:
                continue
            with f.open() as stream:
                for row in map(json.loads,stream):
                    seeds.add(row['cfg']['seed'])
                    hashes.add(row.get('hash'))
                    keys.add(row['key'])
                    noise.add(row.get('noiseSeed'))
    bank=read(d/NAME/'truth.jsonl',SIZE*10)
    families={}
    for expected in design():
        r=bank[expected['key']]
        if any(r[k]!=v for k,v in expected.items()) or len(r['truthXY'])!=24*r['cfg']['fps']:
            raise ValueError('Condiciones alteradas')
        if r['cfg']['seed'] in seeds or r['key'] in keys or r['hash'] in hashes or r['noiseSeed'] in noise:
            raise ValueError('Repetición en el contraste de duración')
        if sha256((d/NAME/'clips'/(r['key']+'.mp4')).read_bytes()).hexdigest()!=r['hash']:
            raise ValueError('Contenido alterado')
        hashes.add(r['hash'])
        noise.add(r['noiseSeed'])
        if families.setdefault(r['group'],r['cfg']['seed'])!=r['cfg']['seed']:
            raise ValueError('Cambio inesperado de geometría')
    if len(set(families.values()))!=SIZE:
        raise ValueError('Familias repetidas')
    return bank


def assess(b,d,out,manifest):
    verify_digest(b,Path(__file__).resolve().parents[1]/'Ritmo30/congelado30.sha256')
    verify_digest(d,manifest/'congelado31.sha256')
    bank=verify(d,b)
    with np.load(d/'ventana31.npz') as f:
        ids=f['keys'].tolist()
        if len(ids)!=len(set(ids)) or f['hashes'].tolist()!=[bank[k]['hash'] for k in ids]:
            raise ValueError('Referencias desalineadas')
        short,long,ok=f['short'],f['long'],f['available']
        if not np.array_equal(short[~ok],long[~ok]):
            raise ValueError('Se modificó una serie sin referencia larga')
        if not np.array_equal(short[:,:,107:114],long[:,:,107:114]):
            raise ValueError('Cambió la trayectoria')
        last,end,onset=f['last'],f['end'],f['onset']
    policy=parameters(d,31)
    before=capture(b,d,short)
    after=capture(b,d,long)
    t0,_=combine(before,policy)
    t1,_=combine(after,policy)
    indexed={k:i for i,k in enumerate(ids)}
    variability=[]
    for r in bank.values():
        i=indexed.get(r['key'])
        r.update(T=None if r['control'] else r['cfg']['t90'],group=(NAME,r['group']),
                 tracked=i is not None,available=False,last=None,end=None,**dict.fromkeys(METHODS))
        if i is None:
            continue
        r.update(available=bool(ok[i]),last=float(last[i]),end=float(end[i]))
        if not before['gate'][i]:
            continue
        r.update(r30_14=float(before['old'][i]),r30_24=float(after['old'][i]),
                 r31_14=float(t0[i]),r31_24=float(t1[i]))
        if not r['control']:
            variability.append(abs(onset[i]-r['onset']))
    rows=list(bank.values())
    pos=[r for r in rows if not r['control']]
    if len(pos)!=960:
        raise ValueError('Conteo de señales incorrecto')
    groups=dict(total=rows,short=[r for r in pos if r['T']<6.],
                medium=[r for r in pos if 6.<=r['T']<8.],long=[r for r in pos if r['T']>=8.])
    summary={g:{k:describe(group,k) for k in METHODS} for g,group in groups.items()}
    paired={}
    for g,subset in groups.items():
        signals=[r for r in subset if not r['control']]
        paired[g]={name:compare(signals,a,c) for name,a,c in
                   [('30','r30_14','r30_24'),('31','r31_14','r31_24'),('joint','r30_14','r31_24')]}
    very=[r for r in groups['long'] if r['r31_14'] is not None]
    a=np.array([r['r30_14']-r['T'] for r in very])
    c=np.array([r['r31_24']-r['T'] for r in very])
    families=sorted({r['group'] for r in groups['long']})
    w=boot(families,31772)[:,[families.index(r['group']) for r in very]]
    diff=(abs(w@c)-.5*abs(w@a))/w.sum(1)
    use=[r for r in pos if r['r31_14'] is not None]
    result=dict(summary=summary,paired=paired,available=sum(r['available'] for r in use),
                fallback=sum(not r['available'] for r in use),
                fallbackLong=sum(not r['available'] for r in very),target=bool(abs(c.mean())<.5*abs(a.mean())),
                differenceToHalf=float(abs(c.mean())-.5*abs(a.mean())),difference95=ci(diff),
                meanOnsetError=float(np.mean(variability)),
                shortDuration=float(np.median(last)),longDuration=float(np.median(end)))
    out.mkdir(exist_ok=True,parents=True)
    with (out/'Ventanas.csv').open('w',encoding='utf-8-sig',newline='') as f:
        writer=csv.writer(f)
        writer.writerow(['id','familia','variante','control','T90_simulado_s','seguimiento','referencia_larga',
                         'fin_corto_s','fin_largo_s',*METHODS,'sha256'])
        for r in rows:
            writer.writerow([r['key'],r['group'][1]+1,r['variant'],int(r['control']),r['T'],
                             int(r['tracked']),int(r['available']),r['last'],r['end'],
                             *(r[k] for k in METHODS),r['hash']])
    (out/'Ventanas.json').write_text(json.dumps(result,indent=2,allow_nan=False)+'\n')
    return result


if __name__=='__main__':
    torch.set_num_threads(2)
    notes=assess(*map(Path,sys.argv[1:4]),Path(sys.argv[4]) if len(sys.argv)>4 else Path(__file__).parent)
    print('Criterio de reducción a la mitad',notes['target'],notes['difference95'])

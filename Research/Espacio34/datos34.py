"""Unir etiquetas solamente en el laboratorio, verificando claves y hashes."""
from pathlib import Path
import json
import numpy as np
from rejilla34 import ROOT,storage,source
from extraer33 import HIST
from predecir34 import read
from datos33 import label,save

OLD=(*HIST,'transferencia')
DEV=('elige','desarrollo','ajuste','seleccion','elige30')
HISTORY=('mezcla31','final31','camara31','habitual31','negativos31')
EXAM=('prueba','desafio')


def labels(bank):
    a=list(map(json.loads,(source(bank)/'truth.jsonl').read_text().splitlines()))
    m={r['key']:r for r in a}
    if len(a)!=len(m):
        raise ValueError('Clave repetida')
    return m


def metadata(bank):
    truth=labels(bank)
    with np.load(storage(bank)/'series'/(bank+'.npz')) as f:
        keys,reasons,hashes=(f[k] for k in ('keys','reasons','hashes'))
    if set(keys)!=truth.keys() or len(keys)!=len(truth):
        raise ValueError('Conjunto incompleto')
    out=[]
    for key,h,why in zip(keys,hashes,reasons,strict=True):
        s=truth[key]
        if s.get('hash',s.get('sha256'))!=h:
            raise ValueError('Cambió el MP4 '+key)
        old=bank in OLD
        out.append(dict(bank=bank,key=str(key),reason=str(why),T=label(s),digest=str(h),
                        group=s['group'] if old else s['seed'],kind=s.get('variant',s.get('kind')),
                        start=s.get('start',s.get('onset')),rep=bool(s.get('replica') or s.get('original')),
                        n=s.get('n'),glove=s['cfg']['glove'] if old else s['glove'],neighbor=s.get('neighbor',False),
                        fine=s.get('fine',False),w=s.get('width'),sweep=s.get('sweep',0.),
                        original=s.get('original'),knot=s.get('knot')))
    return out


def gather(bank):
    rows=metadata(bank)
    ids=[r for r in rows if not r['reason']]
    with np.load(ROOT/'referencia'/(bank+'.npz')) as f:
        q=dict(f)
    if not np.array_equal(q['keys'],[r['key'] for r in ids]):
        raise ValueError('Desalineación de la referencia')
    from confianza34 import optical
    from rejilla34 import inputs
    keys,_,grid=inputs(bank)
    if not np.array_equal(keys,q['keys']):
        raise ValueError('Desalineación espacial')
    q['optics']=np.concatenate([optical(v) for v in np.array_split(grid,(len(grid)+127)//128)])
    q['timing']=check_time(bank,q['keys'],q['rest']&~q['admit'])
    clocks=read(bank,q['keys'])
    for i,r in enumerate(ids):
        r.update(q={k:v[i] for k,v in q.items() if k!='keys'},net=clocks[i],onset=float(q['info'][i,0]))
    return rows


def arrays(rows):
    return ({k:np.asarray([r['q'][k] for r in rows]) for k in rows[0]['q']},
            np.stack([r['net'] for r in rows]),np.array([r['T'] for r in rows]))


def check_time(bank,keys,required):
    file=ROOT/'retiro'/(bank+'.json')
    if not required.any() or bank in OLD:
        return np.zeros(len(keys),bool)
    items=json.loads(file.read_text())
    if any(k not in items for k in keys[required]):
        raise ValueError('Falta comprobar una retirada')
    return np.asarray([items[k]['ok'] if k in items else False for k in keys])

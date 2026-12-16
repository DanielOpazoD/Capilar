"""Identidad del banco, validez de las intervenciones y admisión idéntica por archivo."""
from hashlib import sha256
import sys
from pathlib import Path
import json
import math
import numpy as np
from banco29 import SETS,deficit,RANGES,EXAMS
from inverso29 import register,SPLIT,TIMES
from evaluar26 import read,group_by_scene

ALL=(*EXAMS,SPLIT)
GATES={'combined':'time29','clean':'time29','guardD':'veto29','strictD':'strict29','doubleD':'both29'}


def check_scene(s,group):
    if s=='habitual29':
        if set(group)!={'ab','ba','limpio','igual','ceroA','ceroB','ceroLocal'}:
            raise ValueError('Serie de 27 incompatible')
        return
    first=next(iter(group.values()))
    inverse=s==SPLIT
    fields=['onset','source','law','center','spread','peak','lightA','lightB','lightShape','rho',
            'camera','amount','curve','widths','position','tint','shifted','strength','cameraShift']
    if not inverse:
        fields+=['rate','truthXY']
    families={}
    for tag,r in group.items():
        if any(r[k]!=first[k] for k in fields):
            raise ValueError('Factores mezclados entre variantes')
        if any(v!=first['cfg'][k] for k,v in r['cfg'].items() if k!='t90'):
            raise ValueError('Anatomía modificada')
        slot=r['slot']
        if r['control']!=(slot==(3 if inverse else 4)):
            raise ValueError('Control mal asignado')
        t=r['cfg']['t90']
        if not r['control']:
            lo,hi=(TIMES if inverse else RANGES)[slot]
            if not lo<=t<hi or abs(deficit(t,r)-.1)>1.e-7:
                raise ValueError('Tiempo fisiológico sintético mal definido')
        families.setdefault(slot,[]).append(r)
    for a,b in families.values():
        if a['cfg']!=b['cfg']:
            raise ValueError('T90 cambiado en la prueba de iluminación')
        if inverse:
            if a['tempo']==b['tempo'] or not np.isclose(a['rate']/a['tempo'],b['rate']/b['tempo']):
                raise ValueError('Ritmo externo incorrecto')
        elif s=='inicio29' and not a['control']:
            if a['lit']!=b['lit'] or a['equal']==b['equal']:
                raise ValueError('Iluminación o comienzo incorrectos')
        elif a['lit']==b['lit']:
            raise ValueError('Falta una luz')
    if inverse:
        for tempo in (.70,1.35):
            items=[r for r in group.values() if r['tempo']==tempo]
            if len(items)!=4 or any(r['truthXY']!=items[0]['truthXY'] for r in items):
                raise ValueError('Movimiento mal emparejado')


def validate(g,h):
    register()
    seeds,noise,clips=set(),set(),set()
    for root in (h.parent/'r26',h.parent/'r27',h):
        for f in root.glob('*/truth.jsonl'):
            with f.open() as src:
                for line in src:
                    row=json.loads(line)
                    seeds.add(row['cfg']['seed'])
                    noise.add(row.get('noiseSeed'))
                    clips.add(row.get('hash'))
    ids=set()
    result={}
    for s,(_,n,m) in SETS.items():
        bank=read(g/s/'truth.jsonl',n*m)
        groups=group_by_scene(bank.values())
        if len(groups)!=n or any(len(family)!=m for family in groups):
            raise ValueError('Familias incompletas en '+s)
        for family in groups:
            check_scene(s,family)
            unique={r['cfg']['seed'] for r in family.values()}
            if len(unique)!=1 or unique&seeds:
                raise ValueError('Escenas repetidas en '+s)
            seeds.update(unique)
        for key,r in bank.items():
            path=g/s/'clips'/(key+'.mp4')
            if r['noiseSeed'] in noise or key in ids or r['hash'] in clips:
                raise ValueError('Ruido, identificador o video repetido en '+s)
            if sha256(path.read_bytes()).hexdigest()!=r['hash']:
                raise ValueError('Video alterado en '+s)
            ids.add(key)
            noise.add(r['noiseSeed'])
            clips.add(r['hash'])
        result[s]=dict(scenes=n,videos=n*m)
    return result


def admission(p,old):
    if any(p.get(k)!=v for k,v in old.items()):
        raise ValueError('Se modificó la referencia')
    for src,dst in GATES.items():
        if (src in old)!=(dst in p):
            raise ValueError('Identificador con distinta admisión')
        if dst in p and (not math.isfinite(p[dst]) or p[dst]<=0 or p[dst]!=p['time29']):
            raise ValueError('Tiempo inválido o alterado por el filtro')


def cases(g,s):
    _,n,m=SETS[s]
    folder=g/s
    bank=read(folder/'truth.jsonl',n*m)
    pred=read(folder/'pred29.jsonl',n*m)
    before=read(folder/'pred28D.jsonl',n*m)
    baseline=read(folder/'pred27.jsonl',n*m)
    for key,r in bank.items():
        if any(d[key]['hash']!=r['hash'] for d in (pred,before,baseline)):
            raise ValueError('Comparación de videos distintos')
        if before[key].get('combined')!=baseline[key].get('combined'):
            raise ValueError('El tiempo de 27 se alteró')
        admission(pred[key],before[key])
        r.update(p=pred[key],series=s,group=(s,r['group']))
    return list(bank.values())


if __name__=='__main__':
    print(validate(*map(Path,sys.argv[1:3])))

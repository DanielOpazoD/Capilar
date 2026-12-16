"""Separación por anatomía, integridad de los clips y comprobación de la intervención."""
from hashlib import sha256
import json
from pathlib import Path
import sys
import numpy as np
from banco30 import design,deficit,SETS
from evaluar26 import read,group_by_scene


def verify(b,full=True):
    seeds=set()
    ids=set()
    noise=set()
    clips=set()
    result={}
    for version in range(26,30):
        for path in (b.parent/f'r{version}').glob('*/truth.jsonl'):
            with path.open() as f:
                for row in f:
                    r=json.loads(row)
                    seeds.add(r['cfg']['seed'])
                    ids.add(r['key'])
                    noise.add(r.get('noiseSeed'))
                    clips.add(r.get('hash'))
    for s,(_,n,m) in SETS.items():
        expected={r['key']:r for r in design(s)}
        rows=read(b/s/'truth.jsonl',n*m) if full else expected
        if rows.keys()!=expected.keys() or len(rows)!=n*m:
            raise ValueError('Diseño incompleto en '+s)
        groups=group_by_scene(rows.values())
        if len(groups)!=n or any(len(group)!=m for group in groups):
            raise ValueError('Familias incompletas')
        count=neg=slow=0
        for group in groups:
            members=list(group.values())
            unique={r['cfg']['seed'] for r in members}
            if len(unique)!=1 or unique&seeds:
                raise ValueError('Anatomía repetida')
            seeds.update(unique)
            for r in members:
                key=r['key']
                if key in ids or r['noiseSeed'] in noise:
                    raise ValueError('Identidad o ruido repetido')
                ids.add(key)
                noise.add(r['noiseSeed'])
                if full:
                    if any(r[k]!=v for k,v in expected[key].items()):
                        raise ValueError('Intervención alterada')
                    digest=sha256((b/s/'clips'/(key+'.mp4')).read_bytes()).hexdigest()
                    if digest in clips or digest!=r['hash']:
                        raise ValueError('Archivo alterado o repetido')
                    clips.add(digest)
                    with np.load(b/s/'cache'/(key+'.npz')) as obs:
                        if str(obs['digest'])!=digest:
                            raise ValueError('Observación de otro archivo')
                if r['control']:
                    neg+=1
                    continue
                T=r['cfg']['t90']
                slow+=int(T>=6.)
                if s!='habitual30':
                    if not (abs(deficit(T,r)-.1)<1.e-7 and deficit(T-.01,r)>.1>deficit(T+.01,r)):
                        raise ValueError('T90 incorrecto')
            if s in ('habitual30','negativos30'):
                continue
            for j in range(0,m-2,2):
                a,c=group['senal'+str(j)],group['senal'+str(j+1)]
                if a['lit'] or not c['lit'] or a['cfg']!=c['cfg']:
                    raise ValueError('Par de iluminación incorrecto')
            if members[0]['shared']:
                count+=1
                for t in np.linspace(0.,members[0]['knot'],33):
                    if np.ptp([deficit(t,r) for r in members if not r['control']])>1.e-9:
                        raise ValueError('Los comienzos difieren')
                if full and any((r['truthXY'],r['onset'])!=(members[0]['truthXY'],members[0]['onset']) for r in members):
                    raise ValueError('La trayectoria difiere')
        result[s]=dict(scenes=n,clips=n*m,controls=neg,slow=slow,shared=count)
        print(s,result[s],flush=True)
    return result


if __name__=='__main__':
    b=Path(sys.argv[1])
    full=len(sys.argv)<3 or sys.argv[2]!='plan'
    report=verify(b,full)
    if full:
        (b/'integridad30.json').write_text(json.dumps(report,indent=2)+'\n')

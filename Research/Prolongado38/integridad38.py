"""Separación por mano, tiempos truncados y verificación de archivos antes de contar."""
from collections import Counter
from hashlib import sha256
import json
import numpy as np
from banco38 import BANKS, ROOT, curve, spec, hands, seeds
from observar38 import AXIS
from datos38 import BANKS as TRAIN
from fijar37 import save


def check(name,wait=False):
    signature = sha256()
    unique,keys = set(),set()
    kinds,strata = Counter(),Counter()
    unavailable = 0
    total = 0
    for s,(clips,obs,x) in zip(seeds(name),hands(name,wait=wait),strict=True):
        assert [r['key'] for r in clips]==[r['key'] for r in spec(name,s)]
        assert all(t['group']==s for t in obs)
        assert len(x)==sum(not t['reason'] for t in obs)
        assert np.isfinite(x).all() and x.shape[1:]==(len(AXIS),265)
        assert len(obs)==sum(len(r['counts']) for r in clips)
        total += len(obs)
        for r in clips:
            tag = sha256((ROOT/name/'clips'/(r['key']+'.mp4')).read_bytes()).hexdigest()
            assert tag==r['sha256'] and r['key'] not in keys
            unique.add(tag)
            keys.add(r['key'])
            signature.update(tag.encode())
            assert r['seed']==s
            kinds[r['kind']] += 1
            if r['kind']=='control':
                pos = clips[0]
                exclude = {'key','T','t99','kind','sha256'}
                assert all(value==pos[k] for k,value in r.items() if k not in exclude)
            d = curve(np.linspace(0.,40.,1001),r)
            assert np.isfinite(d).all() and (np.diff(d)<=1.e-7).all()
            if r['T']:
                assert abs(curve(r['T'],r)-.10)<1.e-7
                if r['t99']:
                    assert abs(curve(r['t99'],r)-.01)<1.e-7
                strata['hasta10' if r['T']<=10 else '10a12' if r['T']<=12 else
                       '12a14' if r['T']<=14 else 'mas14'] += 1
            elif r['kind']=='incompleto':
                assert d.min()>.10
            else:
                assert d.max()==0.
            items = [t for t in obs if t['key']==r['key']]
            assert [u['label'] for u in items]==list(r['counts'])
            for t in items:
                key = t['label']
                assert t['count']==r['counts'][key]
                assert (t['count']>40*r['fps']) == (t['reason']=='límite 40 s')
                unavailable += int(t['reason']=='límite 40 s')
                if r['T'] and key.startswith(('t90_','t99_')):
                    ref = r['T'] if key.startswith('t90') else r['t99']
                    delta = ref+float(key.split('_')[1])-t['duration']
                    assert -1.e-6<=delta<=1./r['fps']+1.e-6
                if key=='antes' and r['T']:
                    assert t['duration']<=r['T']-.49999
    return dict(hands=len(seeds(name)),clips=len(keys),unique=len(unique),cuts=total,
                unavailable=unavailable,kinds=dict(kinds),strata=dict(strata),digest=signature.hexdigest())


def verify():
    known = set()
    output = {}
    for name in BANKS:
        assert not known.intersection(seeds(name))
        known.update(seeds(name))
        output[name] = check(name,wait=True)
        print(name,output[name],flush=True)
    summary = {}
    for name in TRAIN:
        with np.load(ROOT/'alumnos'/(name+'.npz')) as f:
            t = f['t']
            summary[name] = dict(n=len(t),above10=int((t>10).sum()),above12=int((t>12).sum()))
    output['learning'] = summary
    save(ROOT/'integridad.json',output)


if __name__=='__main__':
    verify()

"""Verificar separación, pareo óptico, tiempos, integridad de clips y trazabilidad."""
from collections import Counter
from hashlib import sha256
import json
import numpy as np

from banco37 import BANKS, ROOT, spec, curve, seeds
from fijar37 import save


def check(name):
    keys = set()
    digests = {}
    counts = Counter()
    signature = sha256()
    for s in seeds(name):
        with np.load(ROOT/name/f'{s}.npz') as data:
            scenes = json.loads(str(data['scenes']))
            records = json.loads(str(data['records']))
            arrays = data['matrices']
        assert all(r['group']==s for r in records)
        assert len(arrays) == sum(not r['reason'] for r in records) and np.isfinite(arrays).all()
        assert arrays.shape[1:] == (106,265)
        assert len(records) == sum(len(r['counts']) for r in scenes)
        assert [r['key'] for r in scenes] == [r['key'] for r in spec(name,s)]
        for r in scenes:
            assert r['key'] not in keys and r['seed']==s
            keys.add(r['key'])
            tag = sha256((ROOT/name/'clips'/(r['key']+'.mp4')).read_bytes()).hexdigest()
            assert tag == r['sha256']
            signature.update(tag.encode())
            # La visibilidad puede ser nula. No contar píxeles iguales como familias distintas.
            assert digests.setdefault(tag,s)==s
            counts[r['kind']] += 1
            control = next(c for c in scenes if c['slot']==r['slot'] and c['kind']=='control')
            different = {'T','t99','key','kind','sha256'}
            assert all(v==control[k] for k,v in r.items() if k not in different)
            t = np.linspace(0.,40.,1001)
            y = curve(t,r)
            assert np.isfinite(y).all() and (np.diff(y)<=1.e-7).all()
            if r['T']:
                assert abs(float(curve(r['T'],r))-.10)<1.e-7
                if r['t99']:
                    assert abs(float(curve(r['t99'],r))-.01)<1.e-7
            elif r['kind']=='incompleto':
                assert y.min()>.10
            else:
                assert y.max()==0.
            subset = [z for z in records if z['key']==r['key']]
            assert [v['label'] for v in subset]==list(r['counts'])
            for v in subset:
                lab = v['label']
                n = r['counts'][lab]
                assert (n>40*r['fps']) == (v['reason']=='límite 40 s')
                if r['T'] and lab.startswith(('t90_','t99_')):
                    ref = r['T'] if lab.startswith('t90') else r['t99']
                    dt = ref + float(lab.split('_')[1])-v['duration']
                    assert -.000001<=dt<=1./r['fps']+.000001
                if lab=='antes' and r['T']:
                    assert v['duration']<=r['T']-.49999
    return dict(sha256=signature.hexdigest(), hands=len(seeds(name)), files=len(keys),
                different=len(digests),by_kind=dict(counts))


if __name__ == '__main__':
    result = {}
    groups = set()
    for bank in BANKS:
        assert not groups.intersection(seeds(bank))
        groups.update(seeds(bank))
        result[bank] = check(bank)
        print(bank,result[bank],flush=True)
    save(ROOT/'integridad.json',result)

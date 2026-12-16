"""Validaciones de semillas, etiquetas, censura y huellas de los MP4."""
from collections import Counter
from hashlib import sha256
import numpy as np
from banco39 import BANKS,seeds,frames,ROOT,curve
from observar39 import save
from extraer39 import folder


def check():
    seen,hashes,keys = set(),set(),set()
    data = {}
    for name in ('curso','ajuste',*BANKS):
        groups,clips = set(),Counter()
        sign = sha256()
        for r in frames(name):
            assert r['seed'] not in seen
            if name in BANKS:
                assert r['seed'] in seeds(name)
            groups.add(r['seed'])
            assert r['key'] not in keys
            keys.add(r['key'])
            path = folder(name)/(r['key']+'.mp4')
            digest = sha256(path.read_bytes()).hexdigest()
            assert digest==r['sha256'] and digest not in hashes
            hashes.add(digest)
            sign.update(digest.encode())
            if r['T']:
                assert abs(curve(r['T'],r)-.1)<1.e-6
                if r['rest']:
                    assert abs(curve(r['rest'],r)-.01)<1.e-6
                group = '1a8' if r['T']<=8 else '8a10' if r['T']<=10 else (
                    '10a12' if r['T']<=12 else '12a14' if r['T']<=14 else '14a16' if r['T']<=16 else
                    '16a18' if r['T']<=18 else 'mas18')
            else:
                group = r['kind']
                assert (curve(40.,r)>.1 if group=='incompleto' else curve(0.,r)==0.)
            clips[group] += 1
        if name in BANKS:
            assert set(seeds(name))==groups
        data[name] = dict(hands=len(groups),clips=sum(clips.values()),by_group=dict(clips),
                          sha256=sign.hexdigest())
        seen.update(groups)
        print(name,len(groups),sum(clips.values()),flush=True)
    save(ROOT/'integridad.json',data)


if __name__=='__main__':
    check()

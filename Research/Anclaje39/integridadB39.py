"""Comprobar que los archivos de B y C no están en ningún banco anterior de la ronda."""
from collections import Counter
from hashlib import sha256
import sys
import bancoC39
from banco39 import ROOT,BANKS,frames as previous
from banco38 import curve
from replica39 import GROUPS,frames
from observar39 import save


def check(last=False):
    hands,seen,ids = set(),set(),set()
    for name in ('curso','ajuste',*BANKS):
        for r in previous(name):
            hands.add(r['seed'])
            ids.add(r['key'])
            seen.add(r['sha256'])
    report = {}
    banks = dict(GROUPS)
    if last:
        banks.update({k:v[1] for k,v in bancoC39.SETS.items()})
    for name,seeds in banks.items():
        assert set(seeds).isdisjoint(hands)
        digest = sha256()
        clips,local = Counter(),set()
        for r in (frames(name) if name in GROUPS else bancoC39.frames(name)):
            key = r['key']
            assert key not in ids and r['seed'] in seeds
            local.add(r['seed'])
            ids.add(key)
            h = sha256((ROOT/name/'clips'/(key+'.mp4')).read_bytes()).hexdigest()
            assert h not in seen and h==r['sha256']
            seen.add(h)
            digest.update(h.encode())
            t = r['T']
            if t:
                assert abs(curve(t,r)-.10)<1.e-6 and abs(curve(r['rest'],r)-.01)<1.e-6
                group = ('hasta8' if t<=8 else '8a10' if t<=10 else 'mas18' if t>18 else
                         f'{2*int(t//2)}a{2*int(t//2)+2}')
            else:
                group = r['kind']
                assert curve(40.,r)>.10 if group=='incompleto' else curve(0.,r)==0.
            clips[group] += 1
        assert local==set(seeds)
        report[name]=dict(hands=len(seeds),clips=sum(clips.values()),by_group=clips,sha256=digest.hexdigest())
        hands.update(local)
    if last:
        report = {k:report[k] for k in bancoC39.SETS}
    save(ROOT/('integridadC.json' if last else 'integridadB.json'),report)
    print(report)


if __name__=='__main__':
    check('C' in sys.argv[1:])

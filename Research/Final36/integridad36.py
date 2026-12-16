"""Certificar los MP4, las parejas, la separación de familias y los dos cortes de referencia."""
from hashlib import sha256
import json
import numpy as np
from escenarios36 import ROOT,LABELS,STUDY,seeds,load
from datos36 import TRAIN,source
from simular33 import deficit
from datos33 import save


def check():
    families=set()
    digests=set()
    for b in TRAIN:
        for r in map(json.loads,(source(b)/'truth.jsonl').read_text().splitlines()):
            digests.add(r.get('hash',r.get('sha256')))
            if 'seed' in r:
                families.add(r['seed'])
    result={}
    for bank in STUDY:
        durations=[]
        kinds=[]
        removed=0
        total=0
        for seed in seeds(bank):
            assert seed not in families
            families.add(seed)
            rows=load(bank,seed)
            for r in rows:
                clip=ROOT/bank/'clips'/(r['key']+'.mp4')
                h=sha256(clip.read_bytes()).hexdigest()
                assert r['sha256']==h and h not in digests
                digests.add(h)
                total+=1
                if r['T']:
                    assert abs(deficit(r['T'],r)-.10)<1.e-6
                    assert abs(deficit(r['t99'],r)-.01)<1.e-6
                    d=deficit(np.linspace(0.,r['t99'],501),r)
                    assert (np.diff(d)<=1.e-7).all()
                    durations.append([r['T'],r['t99'],r['t99']-r['T']])
                    kinds.append(r['stratum'])
                else:
                    assert np.all(deficit(np.arange(0,30),r)==0.)
                with np.load(ROOT/bank/'datos'/(r['key']+'.npz')) as f:
                    assert h==str(f['digest'])
                    records=json.loads(str(f['records']))
                    assert [k['label'] for k in records]==LABELS
                    removed+=sum(k['reason']=='límite 40 s' for k in records)
            for a,b in zip(rows[::2],rows[1::2],strict=True):
                ignore={'T','t99','kind','key','sha256'}
                assert all(a[k]==b[k] for k in a if k not in ignore)
        result[bank]=dict(files=total,families=len(seeds(bank)),windows=total*len(LABELS),
                          unavailable=removed,strata=np.bincount(kinds).tolist(),
                          medianT90T99Delta=np.median(durations,axis=0).tolist(),
                          rangeT99=[min(q[1] for q in durations),max(q[1] for q in durations)])
        print(bank,result[bank],flush=True)
    save(ROOT/'integridad.json',result)


if __name__=='__main__':
    check()

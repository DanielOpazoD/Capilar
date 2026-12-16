"""Aplicar simultáneamente los tres lectores y una ablación a los mismos archivos."""
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
from banco44 import ROOT,save,samples
from ventanas44 import read
from comparar44 import prior
from politica44 import config,DONE,timeline
from politica43 import timeline as before
from salvaguarda41 import timeline as earlier
from resumen43 import metrics,compare

HERE = Path(__file__).resolve().parent
BANKS = ('breves','mixto')
MODES = ('41C','43','sin_rapido','44')


def check():
    for name,base in [('codigo44',HERE),('congelado44',ROOT)]:
        for line in (HERE/(name+'.sha256')).read_text().splitlines():
            digest,path = line.split()
            if sha256((base/path).read_bytes()).hexdigest()!=digest:
                raise ValueError(path)
    for bank in BANKS:
        assert config()['weights']==json.loads((ROOT/bank/'ventanas/pesos.json').read_text())


def score(r,steps):
    path = list(steps)
    e = path[-1]['event']
    end = r['start']+r['T'] if r['T'] else None
    ok = bool(e and end and e['at']>=end-1.e-7)
    false = bool(e and not ok)
    error = abs(e['t90']-r['T']) if ok else None
    false_state = any(v['state']==DONE and (not end or v['at']<end-1.e-7) for v in path)
    return dict(value=e,ok=ok,fp=false,early=false and bool(end),error=error,hit=ok and error<.5,
                late=e['at']-end if ok else None,wrong_state=false_state,
                state=path[-1]['state'],reason=path[-1]['reason'],
                trace=[[v['at'],v['state'],v['reason'],bool(v['event'])] for v in path])


def dataset(bank):
    for r in samples(bank):
        rest = json.loads((ROOT/bank/'reposo'/(r['key']+'.json')).read_text())
        yield r,read(bank,r),prior(bank,r),rest


def evaluate(bank,cfg):
    for r,z,seq,rest in dataset(bank):
        it = (earlier(seq,cfg['prior']['prior']),before(seq,cfg['prior']),
              timeline(seq,z,rest,cfg,'sin_rapido'),timeline(seq,z,rest,cfg))
        ps = {k:score(r,v) for k,v in zip(MODES,it,strict=True)}
        yield dict(r,bank=bank,predictions=ps,anchor=bool(z),clock=bool(z and z['clock']))


def show(rows):
    for m in MODES:
        p = metrics(rows,m)
        print(m,*(p[k] for k in ('n','positive','accepted','hits','large','fp','early','wrong_state')),
              round(p['mae'] or 0.,4))
    print('compartidos',[(m,{k:v for k,v in compare(rows,m,'44').items() if k in
                         ('common','shared','lost','added','new_fp','removed_fp')}) for m in ('41C','43')])


if __name__=='__main__':
    check()
    cfg = config()
    rows = []
    for bank in BANKS:
        a = list(evaluate(bank,cfg))
        print(bank,flush=True)
        show(a)
        rows.extend(a)
    assert len(rows)==len({r['key'] for r in rows})==1140 and len({r['seed'] for r in rows})==360
    save(ROOT/'cierres.json',rows)
    show(rows)
    for r in rows:
        p = r['predictions']
        if p['44']['fp']:
            print('FP',r['seed'],r['group'],r['level'],p['44']['value']['branch'],p['41C']['fp'],p['43']['fp'])

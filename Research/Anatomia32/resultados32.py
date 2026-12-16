"""Datos de prueba B con remuestreo de familias y límites sobre los controles."""
from collections import defaultdict
from pathlib import Path
import json
import sys
import numpy as np
from contraste32 import read


def score(rows,k):
    used = [r for r in rows if r[k]]
    e = np.array([float(r[k])-float(r['T']) for r in used])
    start = np.array([float(r['start_error']) for r in used])
    return dict(n=len(rows),read=len(e),hits=int(sum(abs(e)<.50)),mae=float(np.mean(abs(e))),
                median=float(np.median(abs(e))),p95=float(np.quantile(abs(e),.95)),
                onset10=int(sum(abs(start)<=.100001)),end50=int(sum(abs(start+e)<.50)),
                both=int(sum((abs(start)<=.100001)&(abs(e)<.50))),
                neighbor_time=sum(abs(float(r[k])-float(r['decoy']))<abs(float(r[k])-float(r['T']))
                                  for r in used if r['kind']=='ambos'))


def report(out):
    rows = read(out,'Testigo')
    assert len(rows)==len({r['key'] for r in rows})==2800
    signals = [r for r in rows if r['T']]
    controls = [r for r in rows if not r['T']]
    assert len(signals)==800 and len(controls)==2000
    assert all(not r['testigo'] or r['testigo']==r['final32'] for r in rows)
    assert not any(r['testigo'] for r in controls)
    assert all(r['final32_t90_pad']=='True' for r in signals if r['testigo'])
    d = dict(upper95=1.-.05**(1./len(controls)))
    for name,test in [('all',lambda r:True),('glove',lambda r:r['glove']=='True'),
                      ('bare',lambda r:r['glove']=='False'),('three',lambda r:r['n']=='3'),
                      ('slow',lambda r:float(r['T'])>=6.),('fast',lambda r:float(r['T'])<6.)]:
        d[name] = {k:score([r for r in signals if test(r)],k) for k in ('base','final32','testigo')}
    paired = defaultdict(list)
    for r in signals:
        paired[r['seed']].append(r)
    assert len(paired)==400 and all(len(a)==2 for a in paired.values())
    def measure(a,k):
        e = [abs(float(r[k])-float(r['T'])) for r in a if r[k]]
        return [len(e),sum(t<.5 for t in e),sum(e)]
    q = np.array([[measure(a,k) for k in ('base','testigo')] for a in paired.values()])
    rng = np.random.default_rng(328905)
    w = rng.multinomial(len(q),np.ones(len(q))/len(q),size=10000)
    n,hits,cost = (w@q.reshape(len(q),-1)).reshape(len(w),2,3).transpose(2,0,1)
    d['paired95'] = {k:np.quantile(x[:,1]-x[:,0],[.025,.975]).tolist()
                     for k,x in [('count',n),('hits',hits),('precision',hits/n),('mae',cost/n)]}
    (out/'Resumen.json').write_text(json.dumps(d,indent=2,allow_nan=False)+'\n')
    print(d['all'],d['paired95'])


if __name__=='__main__':
    report(Path(sys.argv[1]))

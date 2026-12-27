"""Predicciones selladas antes de contrastar con la trayectoria física."""
import json
from hashlib import sha256
from pathlib import Path
import sys
from politica44 import timeline as previous
from politica43 import timeline as earlier
from salvaguarda41 import timeline as first
from examen44 import score
from resumen43 import metrics,compare
from banco45 import ROOT,BANK,records,save
from entradas45 import seal,prior_seq
from politica45 import config,timeline,observations,proposal,veto

HERE = Path(__file__).resolve().parent
MODES = ('41C','43','44','solo_veto','45')


def check():
    for name,folder in [('codigo45',HERE),('congelado45',ROOT)]:
        for line in (HERE/(name+'.sha256')).read_text().splitlines():
            digest,k = line.split()
            if sha256((folder/k).read_bytes()).hexdigest()!=digest:
                raise ValueError(k)


def forecast(seq,inputs,cfg):
    old = cfg['previous']
    path = list(previous(seq,inputs['w'],inputs['rest'],old))
    views = observations(seq,inputs)
    paths = [list(first(seq,old['prior']['prior'])),list(earlier(seq,old['prior'])),path,
             list(timeline(path,views,inputs['m'],cfg,'solo_veto')),
             list(timeline(path,views,inputs['m'],cfg))]
    # Diagnóstico de la señal continua. Nunca retroalimentar la política.
    diag = []
    for v in views:
        d = v['data']
        diag.append(dict(at=v['at'],score=v['score'],halt=d['halt'],now=d['now'],
          change=d['front'],rho=d['rank_rho'],amp=d['amp'],gated=veto(v,cfg['rest']),
          ratio=v['veto']['field']/d['amp'] if v['veto'] and d['amp']>.035 else None,
          candidate=bool(proposal(v,cfg))))
    return dict(zip(MODES,paths,strict=True)),diag


def evaluate(name):
    cfg = config()
    assert json.loads((ROOT/name/'sellos.json').read_text())==seal()
    assert len(list((ROOT/name/'entradas').glob('*.json')))==4*len(BANK[name])
    for r in records(name):
        inputs = json.loads((ROOT/name/'entradas'/(r['key']+'.json')).read_text())
        paths,diag = forecast(prior_seq(name,r),inputs,cfg)
        ps = {k:score(r,p) for k,p in paths.items()}
        yield dict(r,bank=name,predictions=ps,evidence=diag,anchor=bool(inputs['m']))


def report(rows):
    for m in MODES:
        x = metrics(rows,m)
        print(m,*(x[k] for k in ('n','positive','accepted','hits','large','fp','early','wrong_state')),
                  round(x['mae'] or 0.,4),round(x['wait'] or 0.,3))
    print('pareado',compare(rows,'44','45'),flush=True)


if __name__=='__main__':
    check()
    for name in sys.argv[1:] or BANK:
        rows = list(evaluate(name))
        assert len(rows)==len(BANK[name])*4
        save(ROOT/name/'resultados.json',rows)
        print(name)
        report(rows)

"""Caso límite de tres niveles igualmente espaciados bajo una sola exponencial."""
import json
import numpy as np
from banco46 import ROOT,OUT,save
from futuro46 import FUTURE
from analizar46 import ARMS

def theoretical():
    # Tres niveles a 1, 2 y 3 s, exactamente los mismos para todos los tiempos.
    rng = np.random.default_rng(466555)
    out = []
    for duration in (5.,10.,12.,18.,24.):
        ideal = 1.-10.**(-np.arange(1,4)/duration)
        for sd in (0.,.001,.002,.005,.01,.02):
            x = ideal+rng.normal(0.,sd,size=(10000,3))
            a,b = np.diff(x,axis=1).T
            ok = (a>b)&(b>0.)
            q = b[ok]/a[ok]
            t = -np.log(10.)/np.log(q)
            err = abs(t-duration)
            out.append(dict(t90=duration,noise=sd,valid=int(ok.sum()),n=len(a),
                    median=float(np.median(err)),hits=int(np.sum(err<.5))))
            if not sd:
                assert ok.all() and np.max(err)<1.e-9
    return out

def audit():
    summary = {}
    for name in ('limite','general'):
        path = ROOT/name
        a,b = [json.loads((path/f'{p}.json').read_text()) for p in ('fresh','forecast')]
        rows = json.loads((path/'lecturas.json').read_text())
        assert len(a)==sum(bool(u['value']) for r in rows for u in r['predictions'].values())
        assert len(b)==sum(bool(r['forecast']['first']) for r in rows)
        assert all(v['same'] and v['short'] and v['future'] for v in a)
        assert all(v['same'] for v in b)
        summary[name] = dict(complete=len(a),forecasts=len(b),per_model={})
        for k in ARMS:
            items = [u for u in a if u['model']==k]
            summary[name]['per_model'][k] = dict(n=len(items),
                site=sum(u['identity']['correct'] for u in items),
                neighbor=sum(u['identity']['neighbor'] for u in items),
                onset=float(np.median([u['identity']['onset'] for u in items])))
    return summary

def assemble():
    data = {k:json.loads(p.read_text()) for k,p in [('examen',ROOT/'resumen.json'),
            ('anclas',ROOT/'diagnostico.json'),('replica',FUTURE/'resumen.json')]}
    data.update(audit=audit(),exponential=theoretical())
    save(ROOT/'total.json',data)
    dest = __import__('pathlib').Path(__file__).with_name('datos')
    dest.mkdir(exist_ok=True)
    for f in (dest/'Resultados46.json',OUT/'Resultados46.json'):
        f.write_text(json.dumps(data,ensure_ascii=False,indent=2,allow_nan=False)+'\n')
    return data

if __name__=='__main__':
    d = assemble()
    for r in d['exponential']:
        if r['t90']==12.:
            print(r)
    print(d['audit']['general']['per_model']['46'])

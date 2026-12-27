"""Congelar la política tras comparar candidatos en los dos desarrollos autorizados."""
from collections import defaultdict
import numpy as np
from banco38 import ROOT
from lecturas38 import read
from politica38 import decision,hashes,constant
from fijar37 import save


def assemble():
    result = []
    for bank in ('ajuste','dev37'):
        for r,b,v in read(bank):
            if 'final' in b:
                result.append((r,b,v))
    return result


def eligible(r):
    return r['T']>0. and r['duration']>=r['T']


def metrics(items,key):
    e = np.array([u[key]-u['T'] for u in items if u.get(key) is not None])
    return dict(n=len(e),hits=int((abs(e)<.50).sum()),mae=float(abs(e).mean()) if len(e) else None,
                bias=float(e.mean()) if len(e) else None)


def run():
    dest = ROOT/'politica.json'
    if dest.exists():
        raise FileExistsError(dest)
    rows = assemble()
    p = dict(hashes=hashes(),onset=9.2,span=1.5,consensus=10.,future=.025,confidence=2.5,debt=-2.77)
    # Magnitud del desplazamiento fijo de referencia en el tramo plenamente activo.
    # Las observaciones se seleccionan por salida de 37, nunca por duración verdadera.
    deviations = [r['T']-b['final'] for r,b,v in rows if eligible(r) and b['final']>=p['onset']+p['span']]
    p.update(shift=float(np.median(deviations)),shift_n=len(deviations))
    items,alarms = [],[]
    errors = defaultdict(list)
    for r,b,v in rows:
        out = decision(b,v,p)
        alt = decision(b,v,p,require=True)
        assert 'final' in out
        if not eligible(r):
            alarms.append(dict(confirmed='final' in alt,flag='antes' if r['T']>0 else r['kind']))
            continue
        err = abs(r['T']-out['final'])
        errors[r['group']].append(err/out['spread'])
        items.append(dict(r,old=b['final'],main=out['final'],stable=alt.get('final'),
                          phase=v['phase_history'],fraction=v['fraction'],compact=v['compact'],
                          average=(v['phase_history']+v['fraction']+v['compact'])/3.,
                          fixed=constant(b['final'],v,p)))
    worst = [max(v) for v in errors.values()]
    # Descriptivo en selección. No establece garantías en videos nuevos.
    p.update(factor=float(np.quantile(worst,.90,method='higher')),families=len(worst))
    report = dict(alarms=alarms)
    for key,subset in [('hasta8',[r for r in items if r['T']<=8]),
                       ('8a10',[r for r in items if 8<r['T']<=10]),
                       ('mas10',[r for r in items if r['T']>10])]:
        report[key] = {k:metrics(subset,k) for k in
                       ('old','main','stable','fraction','phase','compact','average','fixed')}
    for key in ['t90','t99']:
        subset = [r for r in items if r['T']>10 and r['label'].startswith(key+'_')]
        report[key] = {k:metrics(subset,k) for k in ('old','main','stable','fixed')}
    save(ROOT/'desarrollo.json',report)
    save(dest,p)
    print(report['t90'],report['t99'],p)


if __name__=='__main__':
    run()

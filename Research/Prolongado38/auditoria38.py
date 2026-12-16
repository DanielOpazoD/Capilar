"""Atribución posterior de errores. Jamás se envía la escena simulada al lector."""
from collections import Counter
import json
import numpy as np
from evaluar38 import evaluate, WINDOWS
from lecturas38 import read
from banco38 import ROOT,seeds
from simular33 import motion
from fijar37 import save


def summary(values):
    x = np.asarray(values)
    return dict(mean=float(np.mean(x)),median=float(np.median(x)),p90=float(np.quantile(x,.9)))


def audit():
    records = {}
    for seed in seeds('examen'):
        with np.load(ROOT/'examen'/f'{seed}.npz') as f:
            for r in json.loads(str(f['scenes'])):
                records[r['key']] = r
    rows = []
    for r,(meta,base,_) in zip(evaluate('examen'),read('examen'),strict=True):
        assert r['key']==meta['key'] and r['label']==meta['label']
        if r['flag']=='observable':
            rows.append(dict(r,why=base.get('reason',base['status'])))
    out = {}
    for ref,labels in WINDOWS.items():
        cuts = [r for r in rows if r['T']>10. and r['label'] in labels]
        valid = [r for r in cuts if r['38'] is not None]
        reasons = Counter(r['why'] for r in cuts if r['38'] is None)
        offsets,dist = [],[]
        for r in valid:
            s = records[r['key']]
            offset = r['onset']-r['start']
            center = np.array(s['center'])+motion(.65+offset,s)
            offsets.append(offset)
            dist.append(float(np.linalg.norm(center-r['contact'])/r['radius_px']))
        e = {a:np.asarray([r[a]-r['T'] for r in valid]) for a in ('37','38')}
        a,b = abs(e['37']),abs(e['38'])
        out[ref] = dict(n=len(cuts),measured=len(valid),reasons=dict(reasons),
                        gained=int(((a>=.5)&(b<.5)).sum()),lost=int(((a<.5)&(b>=.5)).sum()),
                        both=int(((a<.5)&(b<.5)).sum()),worse=int((a<b).sum()),
                        onset_abs=summary(abs(np.asarray(offsets))),contact_radii=summary(dist),
                        outside=sum(d>1. for d in dist),
                        absolute_end={k:summary(abs(offsets+v)) for k,v in e.items()},
                        available_after=summary([r['duration']-(r['T'] if ref=='t90' else r['rest']) for r in cuts]))
    save(ROOT/'auditoria.json',out)


if __name__=='__main__':
    audit()

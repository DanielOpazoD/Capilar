"""Análisis posterior sin intervenir en la admisión ni en la estimación."""
from collections import defaultdict
import json
import numpy as np
from banco37 import ROOT, seeds
from evaluar37 import evaluate, WINDOWS
from fijar37 import save
from simular33 import motion


def distribution(values):
    return dict(n=len(values), median=float(np.median(values)),p90=float(np.quantile(values,.9)),
                max=float(max(values))) if len(values) else dict(n=0)


def run():
    rows = [r for r in evaluate('examen') if r['T']>=6 and r['flag']=='observable']
    scene = {}
    for s in seeds('examen'):
        with np.load(ROOT/'examen'/f'{s}.npz') as data:
            for info in json.loads(str(data['scenes'])):
                scene[info['key']] = info
    report = {}
    for kind,labels in WINDOWS.items():
        data = [r for r in rows if r['label'] in labels]
        entry = {}
        for k in [*labels,'todos']:
            subset = [r for r in data if (r['label']==k or k=='todos') and r['37'] is not None]
            err = np.array([r['37']-r['T'] for r in subset])
            offsets, centers, space = [], [], []
            for r in subset:
                spec = scene[r['key']]
                dt = r['onset']-r['start']
                actual = np.asarray(spec['center'])+motion(.65+dt,spec)
                offsets.append(abs(dt))
                centers.append(float(np.linalg.norm(actual-r['contact'])/r['radius_px']))
                space.append(float(r['end']-r['T']))
            entry[k] = dict(measured=len(err), early_half=int((err<=-.5).sum()),
                            late_half=int((err>=.5).sum()), signed=distribution(err),
                            onset_abs=distribution(offsets),distance_radii=distribution(centers),
                            above_radius=sum(d>1. for d in centers),
                            observed_after_T90=distribution(space))
        paired = defaultdict(dict)
        for r in data:
            if r['37'] is not None:
                paired[r['key']][r['label']] = r['37']
        common = [abs(v[labels[2]]-v[labels[1]]) for v in paired.values()
                  if labels[2] in v and labels[1] in v]
        entry['change3to45'] = distribution(common)
        entry['oneSided3to45'] = sum((labels[1] in v) != (labels[2] in v) for v in paired.values())
        entry['capped21'] = sum(r.get('end') is not None and r['end']>=21.249 for r in data)
        report[kind] = entry
    save(ROOT/'auditoria.json',report)


if __name__ == '__main__':
    run()

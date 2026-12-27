"""Elegir la banda con manos de desarrollo. Este programa no carga predicciones de examen."""
from collections import defaultdict
import json
import sys
import numpy as np
from politica40 import timeline
from banco40 import ROOT,curve
from banco39 import frames
from observar39 import save
from representacion40 import state
from inferir40 import hashes
from metricas40 import confusion


def estimate():
    errors = defaultdict(list)
    report = {}
    for name in ('ajuste','riesgo'):
        assert hashes()==json.loads((ROOT/name/'red.json').read_text())
        visits,events,wrong = [],[],[]
        for r in frames(name):
            seq = json.loads((ROOT/name/'modelo'/(r['key']+'.json')).read_text())
            seen = list(timeline(seq,dict(factor=1.)))
            for v in seen:
                u = v['at']-r['start']
                truth = state(curve(u,r),curve(u-2.,r),u,r['kind']=='control')
                visits.append(dict(state=v['state'],truth=truth))
            e = seen[-1]['event']
            if not e:
                continue
            if not r['T'] or e['at']<r['start']+r['T']-1.e-7:
                wrong.append(r['key'])
                continue
            err = abs(e['t90']-r['T'])
            errors[r['seed']].append(err/e['spread'])
            events.append((err,e['at']-r['start']-r['T']))
        report[name] = dict(confirmed=len(events),hits=sum(err<.5 for err,_ in events),
                            under5=sum(wait<5 for _,wait in events),false=wrong,states=confusion(visits))
    values = np.array([max(e) for e in errors.values()])
    factor = float(np.quantile(values,.90,method='higher'))
    return report,dict(factor=factor,hands=len(values),hashes=hashes())


if __name__=='__main__':
    report,cfg = estimate()
    print(report,cfg['factor'])
    if '--fijar' in sys.argv:
        assert not any(a['false'] for a in report.values())
        dest = ROOT/'politica.json'
        if dest.exists() and json.loads(dest.read_text())!=cfg:
            raise ValueError('No modificar una política ya fijada')
        save(ROOT/'desarrollo.json',report)
        save(dest,cfg)

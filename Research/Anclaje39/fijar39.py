"""Políticas elegidas sobre desarrollo antes de abrir las comparaciones del examen."""
from collections import defaultdict
import json
import numpy as np
from familias39 import ROOT,develop,profile,first,save
from politica39 import hashes

ORIGINAL = dict(signal=3.25,witness=3.5,glare=.065,flash=.08,spatial=.10,rest=.135,
                risk=.085,debt=2.6,confirm=2.,future=.035,delay=1.,max_delay=8.,
                scatter=.48,range=1.5,change=1.85,weight=.6,advance=.30,native=True)
STRICT = dict(ORIGINAL,signal=4.,witness=4.,glare=.055,flash=.060,rest=.095,risk=.03,
              confirm=3.5,debt=3.,future=.010,change=1.1,delay=1.5,native=False)


def radius(z,p):
    values = defaultdict(list)
    for r,cases in z:
        out = first(cases,p)
        if out and r['T'] and out['at']>=r['start']+r['T']:
            values[r['seed']].append(abs(out['t90']-r['T'])/out['spread'])
    per = [max(e) for e in values.values()]
    return dict(factor=float(np.quantile(per,.9,method='higher')),groups=len(per))


def run():
    dest = ROOT/'politica.json'
    if dest.exists():
        raise FileExistsError(dest)
    z = develop()
    assert len(z)==929
    policies = dict(main=ORIGINAL,strict=STRICT)
    report = {name:profile(z,p) for name,p in policies.items()}
    report['regular'] = profile(z,ORIGINAL,regular=True)
    report['wide'] = profile(z,dict(ORIGINAL,glare=.40,flash=.4,spatial=.5,change=9.,range=15.,
                                    max_delay=35.,signal=2.,witness=2.5,risk=.10,rest=.17,
                                    debt=2.5,confirm=1.7,future=.09,native=False))
    for name,p in policies.items():
        if report[name]['alarms']:
            raise ValueError((name,report[name]['alarms']))
        p.update(radius(z,p))
    save(ROOT/'desarrollo.json',report)
    save(dest,dict(hashes=hashes(),**policies))


if __name__=='__main__':
    run()

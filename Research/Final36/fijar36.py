"""Comparación y calibración del desarrollo antes de abrir el examen."""
from collections import defaultdict
import json
import numpy as np
from escenarios36 import ROOT
from banco36 import gather
from politica36 import decision,fingerprints
from datos33 import save


def summary(rows):
    true=[r for r in rows if r['T'] and r['duration']>=r['T']]
    errors=[abs(r['T']-r['final']) for r in true if 'final' in r]
    return dict(n=len(true),read=len(errors),hits=sum(z<.5 for z in errors),
                mae=float(np.mean(errors)) if errors else None,
                fp=sum('final' in r and not r['T'] for r in rows),
                early=sum('final' in r and r['T']>r['duration'] for r in rows))


def run():
    if (ROOT/'politica.json').exists():
        raise FileExistsError('Política ya creada')
    rows=gather('elige')
    sel=[r for r in rows if r['group']<860065]
    p=dict(mix=.50,limit=.60,floor=6.,hashes=fingerprints())
    study={}
    # Mostrar el coste de variar la concordancia con el resto de decisiones fijo.
    for margin in [.45,.6,.8,1.,100.]:
        policy=dict(p,limit=margin)
        use=[dict(r,**decision(r,policy)) for r in sel]
        study[str(margin)]=summary(use)
    test=[dict(r,**decision(r,p)) for r in rows if r['group']>=860065]
    # Una contribución por mano, el peor error relativo de sus cifras pos-T99.
    errors=defaultdict(list)
    for r in test:
        if r['label'].startswith('t99_') and r['T'] and 'final' in r:
            errors[r['group']].append(abs(r['final']-r['T'])/r['uncertainty'])
    values=sorted(max(z) for z in errors.values())
    rank=int(np.ceil(.9*(len(values)+1)))
    if rank>len(values):
        raise ValueError('Calibración insuficiente')
    p.update(factor=values[rank-1],families=len(values))
    print(study,summary(test),len(values),p['factor'])
    save(ROOT/'desarrollo.json',dict(selection=study,calibration=summary(test)))
    save(ROOT/'politica.json',p)


if __name__=='__main__':
    run()

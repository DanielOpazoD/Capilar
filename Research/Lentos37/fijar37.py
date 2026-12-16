"""Selección descriptiva de desarrollo. No importa ni evalúa películas del examen."""
from collections import defaultdict
import json
import math
import numpy as np

from combinar37 import read
from banco37 import ROOT
from politica37 import decision, hashes
import politica36


def save(path, obj):
    path.write_text(json.dumps(obj, ensure_ascii=False, indent=2, allow_nan=False)+'\n')


def run():
    dest = ROOT/'politica.json'
    if dest.exists():
        raise FileExistsError(dest)
    data = [row for b in ('desarrollo','mesetaDev') for row in read(b)]
    p = dict(hashes=hashes(), mix=.65, rest=.15, strict=.11)
    study = {}
    residuals = defaultdict(list)
    for mode in ['36', 'simple', 'sin_reposo', 'principal', 'estricto']:
        added = []
        alarms = 0
        for r, q, z in data:
            base = politica36.decision(q, politica36.load())
            if mode == '36':
                choice = base
            elif mode == 'simple':
                choice = politica36.decision(q, dict(politica36.load(), limit=.85))
            else:
                choice = decision(q, z, p, mode)
            if 'final' not in choice or ('final' in base and mode != '36'):
                continue
            if r['T'] <= 0. or r['duration'] < r['T']:
                alarms += 1
                continue
            error = abs(choice['final']-r['T'])
            added.append((r, error))
            if mode == 'principal':
                residuals[r['group']].append(error/choice['uncertainty'])
        summary = dict(alarms=alarms, families=len({r['group'] for r,_ in added}))
        for name in ['total','t99','t90']:
            e = [u for r,u in added if name == 'total' or
                 (r['T'] >= 6 and r['label'].startswith(name+'_'))]
            summary[name] = dict(read=len(e), hits=sum(v<.5 for v in e),
                                 mae=float(np.mean(e)) if e else None)
        study[mode] = summary
    if study['principal']['alarms'] or study['estricto']['alarms']:
        raise ValueError('Alarmas nuevas en desarrollo')
    # Peor residuo de cada mano. Estimación descriptiva en la muestra de selección,
    # sin garantía de cobertura para otra población.
    worst = sorted(max(a) for a in residuals.values())
    p.update(families=len(worst), factor=worst[min(len(worst),math.ceil(.9*(len(worst)+1)))-1])
    save(ROOT/'desarrollo.json', study)
    save(dest,p)
    print(json.dumps(study, indent=1), p['factor'])


if __name__ == '__main__':
    run()

"""Cuánto se desplaza el centro del lector al mover la presión lateralmente."""
from collections import defaultdict
from pathlib import Path
import json,csv
import numpy as np
from banco50 import ROOT,HERE,OUT
from centro50 import SHIFTS

def load(name):
    records = json.loads((ROOT/('optico-'+name+'.json')).read_text())
    groups = defaultdict(dict)
    for r in records:
        groups[r['seed'],r['variant']][r['shift']] = r
    return records,groups

def effect(group):
    left,mid,right = [group[k] for k in SHIFTS]
    def shift(r):
        return r['diagnostic']['delta'] if r['diagnostic'] else [0.,0.]
    a,b = left['geo'],right['geo']
    goal = np.subtract(b['truth'],a['truth'])
    delta = np.subtract(b['predicted'],a['predicted'])
    new = delta+np.subtract(shift(right),shift(left))
    distance = np.linalg.norm(goal)
    return np.array([distance,delta@goal/distance,new@goal/distance,
               delta@goal/distance**2,new@goal/distance**2])

def report():
    rows,groups = load('desplazado')
    summary = {}
    for k in ['camara','parcial']:
        v = np.stack([effect(q) for (s,key),q in groups.items() if key==k and len(q)==3])
        samples = np.random.default_rng(5016).integers(len(v),size=(5000,len(v)))
        summary[k] = dict(n=len(v),ordered=['desplazamiento real','anatomía','óptico','razón anatomía','razón óptico'],
                   median=np.median(v,0).tolist(),ci=np.percentile(np.median(v[samples],1),[2.5,97.5],axis=0).T.tolist(),
                   at_least_half=(v[:,3:]>=.5).sum(0).tolist())
        print(k,summary[k])
    for folder in (HERE/'datos',OUT):
        (folder/'RespuestaLateral50.json').write_text(json.dumps(summary,indent=1,ensure_ascii=False)+'\n')
    lookup = {r['key']:r for r in rows+load('principal')[0]}
    with (OUT/'Centros.csv').open('w',encoding='utf-8-sig',newline='') as f:
        out = csv.writer(f)
        out.writerow(['banco','mano','escena','desplazamiento','archivo','guante','mapeado','emitio',
                      'distancia_inicial_en_radios','distancia_optica_en_radios','soporte_optico','fraccion_inicial_en_zona_50'])
        for k in ('principal','desplazado'):
            for v in json.loads((ROOT/('sitio-'+k+'.json')).read_text()):
                line = [k,v['seed'],v['variant'],v['shift'],v['key'],v['glove'],bool(v['geo']),v['has']]
                if v['geo']:
                    r = lookup[v['key']]
                    g = r['geo']
                    difference = np.subtract(g['predicted'],g['truth'])
                    delta = r['diagnostic']['delta'] if r['diagnostic'] else [0.,0.]
                    line += [np.linalg.norm(difference)/g['radius'],np.linalg.norm(difference+delta)/g['radius'],
                             bool(r['diagnostic']),g['center_half']]
                else:
                    line += [None]*4
                out.writerow(line)

if __name__=='__main__':
    report()

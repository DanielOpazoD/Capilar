"""Visor sin conexión. Las curvas del simulador se unen solo para explicar un examen ya puntuado."""
from pathlib import Path
import json
import numpy as np
from banco42 import ROOT,records,curve


def load(tag):
    return json.loads((ROOT/(tag+'.json')).read_text())


def view():
    result = load('resultados')
    index = {r['key']:r for r in load('lecturas')}
    pairs = {}
    for r in records():
        if r['type'] not in ('parcial','retoma','supera'):
            continue
        seed = str(r['seed'])
        cell = pairs.setdefault(seed,dict(delay=round(r['resume']-r['pause']),begin=r['start']+r['pause'],
                                end=r['start']+r['resume'],plateau=round(100*(1.-r['floor']))))
        t = np.arange(0.,40.,.1)
        truth = (100.*(1.-curve(t-r['start'],r))).round(3)
        obs = index[r['key']]
        cell[r['type']] = dict(points=truth.tolist(),T=r['T'],a=obs['41C'],b=obs['42'],f=obs['42F'])
    payload = json.dumps(dict(rows=result,pairs=pairs),ensure_ascii=False,allow_nan=False,separators=(',',':'))
    template = Path(__file__).with_name('panel42.html').read_text()
    path = ROOT.parents[2]/'outputs'/'Capilar-42'/'Piloto42.html'
    path.parent.mkdir(exist_ok=True,parents=True)
    path.write_text(template.replace('__DATA__',payload))


if __name__=='__main__':
    view()


if __name__=='__main__':
    view()

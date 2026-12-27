"""Mostrar parejas auténticas del banco de MP4 del examen sin retroalimentar el lector."""
import json,shutil
from pathlib import Path
import numpy as np
from banco46 import ROOT,OUT,curve

def pack(a,b,tag):
    events = [r['predictions'][k]['value'] for r in (a,b) for k in ('45E','46','46B')]
    end = min(39.9-b['start'],max([b['T']+6.]+[e['at']-b['start']+.5 for e in events if e]))
    split = min(a['split'],b['split'])
    at = np.linspace(0.,end,601)
    both = []
    for r in (a,b):
        key = r['key']+'.mp4'
        shutil.copyfile(ROOT/'limite'/'clips'/key,OUT/'pares'/key)
        values = (100*(1.-curve(at,r))).round(4).tolist()
        events = {k:r['predictions'][k]['value'] for k in ('45E','46','46B')}
        both.append(dict(file='pares/'+key,truth=values,events=events,first=r['forecast']['first']))
    return dict(label=tag,start=b['start'],split=split,t=b['T'],end=end,fps=b['fps'],pair=both)

def build():
    rows = json.loads((ROOT/'limite'/'lecturas.json').read_text())
    pairs = list(zip(rows[::2],rows[1::2],strict=True))
    (OUT/'pares').mkdir(exist_ok=True)
    conditions = [('Predicción compartida',lambda a,b:a['forecast']['first'] and
                 a['forecast']['first']['at']<a['start']+a['split']-1.),
                 ('Doble cierre',lambda a,b:a['predictions']['46']['fp'] and b['predictions']['46']['ok']),
                 ('Acierto rápido',lambda a,b:not a['predictions']['46B']['fp'] and
                  b['predictions']['46B']['hit'] and b['predictions']['46B']['late']<5.)]
    used = set()
    sample = []
    for name,fn in conditions:
        a,b = next((a,b) for a,b in pairs if fn(a,b) and a['seed'] not in used)
        used.add(a['seed'])
        sample.append(pack(a,b,name))
    html = Path(__file__).with_name('panel46.html').read_text()
    (OUT/'Explorar.html').write_text(html.replace('/*DATA*/null',json.dumps(sample,separators=(',',':'))))

if __name__=='__main__':
    build()

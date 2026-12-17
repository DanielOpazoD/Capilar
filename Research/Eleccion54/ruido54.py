"""Prueba descriptiva de los indicadores ya fijados en parejas con iluminación compartida."""
from collections import defaultdict
import numpy as np
import json,csv
from gradiente54 import map_at
from replica54 import batch
from banco54 import HERE,OUT
from banco45 import load_track
from secuencia54 import propagate

def contrast(z):
    field = map_at(z)
    if field is None:
        return
    q = propagate(z)
    c = field[1][:,:25]
    return np.r_[np.median(c[:5])-np.median(c[-5:]),
                 np.linalg.norm(q['color_vecinos']),np.linalg.norm(q['corregido_vecinos'])]

def paired(bank):
    _,folder,ids = batch(bank)
    for hand in ids:
        data = json.loads((folder/f'{hand}.json').read_text())
        def add(case,a,b):
            assert a['spec']==b['spec'] and a['shift']==b['shift'] and a['seed']==b['seed']
            x,y = [contrast(load_track(folder/(v['key']+'.npz'))) for v in (a,b)]
            return dict(hand=hand,case=case,bank=bank,positive=a['key'],control=b['key'],
                       spec=a['spec'],diff=(x-y).tolist() if x is not None and y is not None else None)
        for b in data:
            if b['variant']=='parcial':
                a = next(v for v in data if v['variant']=='reanuda' and v['spec']==b['spec'])
                yield add('reanuda frente a parcial',a,b)
            if b['variant']=='nulo':
                a = next(v for v in data if v['variant']=='normal' and v['spec']==b['spec'] and v['shift']==b['shift'])
                yield add('continua frente a nulo',a,b)
def main():
    items = [r for k in ('principal','variable') for r in paired(k)]
    info = {}
    with (OUT/'Ruido.csv').open('w',encoding='utf-8-sig',newline='') as f:
        w = csv.writer(f)
        w.writerow(['mano','banco','caso','positivo','control','reflejo','diferencia_global','diferencia_vecinos','diferencia_corregida'])
        for r in items:
            w.writerow([r[k] for k in ('hand','bank','case','positive','control','spec')]+(r['diff'] or ['']*3))
    for k in sorted(set((a['bank'],a['case'],a['spec']) for a in items)):
        rows = [a for a in items if (a['bank'],a['case'],a['spec'])==k]
        valid = [a['diff'] for a in rows if a['diff'] is not None]
        x = np.array(valid)
        info[' / '.join(map(str,k))] = dict(total=len(rows),n=len(x),wins=(x>0).sum(0).tolist(),ties=(x==0.).sum(0).tolist())
    (HERE/'datos'/'Ruido.json').write_text(json.dumps(info,ensure_ascii=False,indent=2)+'\n')
    print(info)

if __name__=='__main__':
    main()

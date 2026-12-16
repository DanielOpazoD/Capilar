"""Perturbación posterior a la fijación. Dilatar solo la trayectoria registrada, sin alterar su amplitud."""
from collections import defaultdict
import json
import numpy as np
import torch
from observar38 import AXIS, ROOT
from inferir38 import by_phase, by_fraction, change_speed
from datos38 import colors
from banco38 import stream
from lecturas38 import read
from fijar37 import save


def run():
    errors = defaultdict(lambda:defaultdict(list))
    for scale in (.6,1.5):
        buf = []
        def flush():
            if not buf:
                return
            x = change_speed(np.stack([x for x,_,_ in buf]),scale)
            m = torch.from_numpy(x[:,:,-1])
            z = torch.from_numpy(colors(x))
            fraction = by_fraction(z,m)
            phase = by_phase(z,m)
            for j,(_,v,group) in enumerate(buf):
                for k,trial in [('fraction',fraction[j]),('phase_history',phase[j])]:
                    errors[f'{scale:g}'][k].append((group,abs(v[k]-trial[k]/scale)))
            buf.clear()
        for (r,x),(meta,_,v) in zip(stream('examen'),read('examen'),strict=True):
            assert (r['key'],r['label'])==(meta['key'],meta['label'])
            if (not v or r['T']<=10. or not r['label'].startswith(('t99_','t90_'))
                    or scale*v['end']>AXIS[-1]):
                continue
            buf.append((x,v,r['group']))
            if len(buf)==48:
                flush()
        flush()
    def describe(items):
        e = np.array([v for _,v in items])
        return dict(n=len(items),families=len({i for i,_ in items}),median=float(np.median(e)),
                    p90=float(np.quantile(e,.90)),within25=int((e<=.25).sum()))
    save(ROOT/'escala.json',{s:{k:describe(v) for k,v in a.items()}for s,a in errors.items()})


if __name__=='__main__':
    torch.set_num_threads(1)
    run()

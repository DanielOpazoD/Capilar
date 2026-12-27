"""Prueba aislada del lector de nivel. No son MP4 adicionales ni cierres automáticos."""
from itertools import islice
import json
import numpy as np
import torch
from banco43 import ROOT,AXIS,records,save,optical
from red43 import infer


def probes():
    for r in records('examen'):
        if r['group']!='parcial':
            continue
        with np.load(ROOT/'examen'/'mallas'/(r['key']+'.npz'),allow_pickle=False) as f:
            rows = json.loads(str(f['seq']))
            if not len(f['x']):
                continue
            x = f['x'][-1]
            m = next(z['m'] for z in rows[::-1] if not z['m']['reason'])
        target = max(2.6,r['start']+r['stop']-m['onset'])
        i = int(np.searchsorted(AXIS,target))
        if i+50>=len(x) or x[i,-1]<.5 or x[2:8,-1].sum()<4:
            continue
        # La cámara tampoco cambia aquí. Diez copias iniciales igualan la ventana final.
        a = x.copy()
        a[i+1:] = 0.
        a[i+1:i+11] = x[i]
        b = a.copy()
        b[i+11:i+51] = x[i]
        drift = b.copy()
        # Control de Neon. Modificar solo la falange en los últimos ocho segundos.
        dt = np.arange(1,41)*.20
        drift[i+11:i+51,151:258:3] *= np.exp(-np.minimum(.12,.06*dt))[:,None]
        yield r['seed'],i,[a,b,drift]


def summarize(a):
    delta = a[:,1:]-a[:,:1]
    def stats(j):
        d = delta[:,j]
        return dict(mean=float(d.mean()),absolute=float(abs(d).mean()),maximum=float(abs(d).max()),
                    lower=int((d<-.01).sum()),cross=int(((a[:,0]>.1)&(a[:,j+1]<=.1)).sum()))
    return dict(above=int((a[:,0]>.1).sum()),copy=stats(0),drift=stats(1))


def audit():
    torch.set_num_threads(1)
    gen = probes()
    rows = []
    while group:=list(islice(gen,16)):
        frames = np.concatenate([z[2] for z in group])
        old = optical(frames)
        d = infer(frames)[:,:,0]
        for j,(seed,i,_) in enumerate(group):
            a = [old[3*j+k]['debt'] for k in range(3)]
            b = [float(np.median(d[3*j+k,i+n-4:i+n+1])) for k,n in enumerate([10,50,50])]
            rows.append(dict(seed=seed,prior=a,new=b))
    save(ROOT/'copias.json',rows)
    return dict(n=len(rows),**{k:summarize(np.array([r[k] for r in rows])) for k in ('prior','new')})


if __name__=='__main__':
    out = audit()
    assert out['new']['copy']['maximum']<1.e-6
    save(ROOT/'copia_resumen.json',out)
    print(out)

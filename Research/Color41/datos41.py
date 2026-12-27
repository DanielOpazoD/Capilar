"""El color del segundo MP4 solo existe en la función de pérdida y en la evaluación."""
import sys
import numpy as np
from banco41 import ROOT
from banco40 import ROOT as OLD
from representacion40 import optics
from cromatico41 import color
from observar39 import save

OLD_SETS = ('curso','formar','escuela')


def blocks(paths):
    for j in range(0,len(paths),24):
        rows = []
        for p in paths[j:j+24]:
            with np.load(p,allow_pickle=False) as f:
                if not len(f['t']):
                    continue
                x,y,t,d,m,g = (f[k] for k in ('x','y','t','d','m','g'))
                # Una curva sin déficit como negativo por mano emparejada.
                if m.any():
                    i = int(np.argmax(m))
                    x = np.concatenate((x,y[i:i+1]))
                    y = np.concatenate((y,y[i:i+1]))
                    d = np.concatenate((d,np.zeros_like(d[:1])))
                    t,m,g = np.r_[t,0.],np.r_[m,1],np.r_[g,g[i]]
                rows.append((x,y,t,d,m,g,np.r_[np.zeros(len(t)-int(m.any())),np.ones(int(m.any()))]))
        if not rows:
            continue
        x,y,t,d,m,g,empty = map(np.concatenate,zip(*rows))
        z = optics(x)
        observed = color(x)
        truth = color(y)
        # Etiqueta de la rama espacial ciega al contacto.
        shaft = z[:,:,1]-z[:,:,0]
        yield dict(z=z,mask=x[:,:,-1],t=t,d=d,paired=m,family=g,empty=empty,
                   offset=(truth-shaft)/.05,gap=(observed-truth)/.10)


def historical(name):
    with np.load(OLD/(name+'.npz'),allow_pickle=False) as f:
        arrays = {k:f[k] for k in ('z','mask','t','d','family','empty')}
    arrays['paired'] = np.zeros_like(arrays['t'])
    arrays['offset'] = np.zeros_like(arrays['d'])
    arrays['gap'] = np.zeros_like(arrays['d'])
    return arrays


def prepare(trial=False):
    paths = sorted((ROOT/'enseñanza').glob('*.npz'))
    if not trial:
        assert len(paths)==916
    records = list(blocks(paths))
    twins = set(int(v) for r in records for v in r['family'])
    prev = [historical(k) for k in OLD_SETS]
    assert not twins.intersection(set(np.concatenate([a['family'] for a in prev])))
    records.extend(prev)
    out = {k:np.concatenate([a[k] for a in records]).astype('f' if k!='family' else 'i')
           for k in records[0]}
    assert all(np.isfinite(a).all() for a in out.values())
    affirmative = out['t']>0
    pair = out['paired']>.5
    stats = dict(files=len(paths),n=len(pair),positive=int(affirmative.sum()),controls=int(out['empty'].sum()),
                 twins=len(twins),hands=len(set(out['family'])),targets=int((pair & (out['empty']==0)).sum()))
    print(stats,flush=True)
    dst = ROOT/('piloto.npz' if trial else 'datos.npz')
    with dst.with_suffix('.part').open('wb') as f:
        np.savez(f,**out)
    dst.with_suffix('.part').replace(dst)
    if not trial:
        save(ROOT/'formacion.json',stats)


if __name__=='__main__':
    prepare('--piloto' in sys.argv)

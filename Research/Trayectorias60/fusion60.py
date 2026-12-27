"""Combinar estimaciones por pérdida prevista. El permiso se calcula por separado."""
import os,sys
import numpy as np
from banco60 import ROOT,pool_init
from contraste60 import curves,features
from preparar60 import read
from arbol60 import apply,fit,fold,save,load,estimate
from distribucion60 import summarize,distribution

LABELS = ['lector 59','ancla 59','huella','campo','media','sin reflejo','bruto','memoria','testigo',
          'mediana temporal','ventana temporal']

def forest_input(clocks,office,extra,dist):
    c,aux = summarize(clocks,dist)
    # La última columna es evidencia de cruce y no calcula segundos.
    return c,np.c_[office,extra,aux[:,:-1]],aux

def validation(h,start,export=False):
    with np.load(ROOT/f'fuera-{start}.npz') as z:
        assert np.array_equal(z['key'],h['key'])
        dist = {k:z[k] for k in ('a','b')}
    y = h['y']
    part = fold(y)
    data = {k:forest_input(h['times'],h['f'],h[k+'f'],dist[k]) for k in dist}
    pred = {k:np.zeros((len(y),40)) for k in data}
    g = h['g']
    for j in range(6 if export else 5):
        learn = part!=j
        assert not set(y[learn,0])&set(y[~learn,0])
        # Una versión de cada caso por bosque, sin contar el mismo video dos veces.
        rng = np.random.default_rng(60411+j)
        use = (rng.random(len(y))<.69)[:,None]
        c,f,aux = (np.where(use,a,b) for a,b in zip(data['a'],data['b']))
        p = estimate(c,f,np.c_[g,aux[:,-1]],y,learn,176 if j==5 else 84)
        if j<5:
            for key,(c,f,aux) in data.items():
                pred[key][~learn] = apply(c[~learn],f[~learn],np.c_[g,aux[:,-1]][~learn],p)
        else:
            save('selector60',p)
        print('fusión',j,flush=True)
    for key,(c,f,aux) in data.items():
        assert np.isfinite(np.c_[c,f,aux,pred[key]]).all()
        np.savez(ROOT/f'desarrollo-{key}{start}.npz',c=c,y=y,g=g,a=pred[key],info=h['info'],
                 post=h['f'][:,-62:],neural=aux)

def observe(x,w,c,f,g,active):
    seq,info = curves(**{k:x[k][None] for k in ('t','rgb','local','shift','q')},
                      origin=np.asarray(w['origin'])[None],active=active)
    dist = distribution(seq,c,f)
    clocks,evidence,stats = forest_input(c,f,features(seq,c),dist)
    pred = apply(clocks,evidence,np.c_[g,stats[:,-1]],load('selector60'))
    return clocks,pred,info,stats

if __name__=='__main__':
    pool_init()
    start = int(sys.argv[1]) if len(sys.argv)>1 else 0
    validation(read(start),start,start==0)

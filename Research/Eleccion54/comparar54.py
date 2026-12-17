"""Un único pliegue por mano. Comparar propuesta con propuesta antes de combinar."""
import numpy as np
import time,json,sys
from hashlib import sha256
from aprender54 import material,load
from banco54 import HERE,ROOT
from rasgos54 import N,BASE,candidates
from riesgo54 import paired,infer
from entrenar53 import fit

def labels(d):
    t = d['times']
    z = d['y'][:,None]-t
    error = abs(z)
    diff = error[:,BASE:]-error
    distance = abs(t-t[:,BASE:])
    good = np.clip((.615-error)/.23,0.,1.)
    hit = good-good[:,BASE:]
    # La primera etiqueta aprende el sentido de la corrección, limitado por el desacuerdo.
    return np.stack([diff/(.30+distance),diff.clip(-2.,2.),hit],-1),good,np.tanh(z[:,BASE]/.48)

def predict_pack(d,ii,p):
    parts = [infer(d,ii[i:i+160],p) for i in range(0,len(ii),160)]
    return {k:np.concatenate([a[k] for a in parts]) for k in parts[0]}

def learn(d,train,count):
    ii = np.flatnonzero(d['ok']&train)
    label,hit,under = labels(d)
    x = paired(d,ii)
    y = np.c_[label[ii].reshape(len(ii),-1),hit[ii],under[ii]]
    w = d['weight'][ii]
    p = fit(x,y,w,'a',count,5,.145)
    # El segundo modelo compara con el reloj de referencia. No repetir la identidad trivial.
    ids = np.arange(len(ii)*N).reshape(-1,N)[:,:BASE].ravel()
    m = candidates(d,ii)[ids]
    y = label[ii,:BASE].reshape(-1,3)
    importance = np.abs(d['times'][ii,:BASE]-d['times'][ii,BASE:]).clip(.12,1.)
    wt = (w[:,None]*importance**.5).ravel()
    p.update(fit(m,y,wt,'b',count,14,.070))
    return p

def main():
    d = material()
    t = time.monotonic()
    out = {}
    for fold in range(6):
        train = d['fold']!=fold
        use = ~train
        assert not set(d['hands'][train])&set(d['hands'][use])
        p = learn(d,train,80 if fold<5 else 192)
        if fold<5:
            pr = predict_pack(d,np.flatnonzero(use),p)
            for k,v in pr.items():
                if k not in out:
                    out[k] = np.zeros((len(train),*v.shape[1:]),dtype=v.dtype)
                out[k][use] = v
        print(fold,round(time.monotonic()-t,1),flush=True)
        if fold==4:
            np.savez(ROOT/'pares-oof.npz',**out)
    path = ROOT/'pares54.npz'
    np.savez_compressed(path,**p)
    (HERE/'pares.sha256').write_text(sha256(path.read_bytes()).hexdigest()+'  '+path.name+'\n')
    pilot = load('piloto')
    np.savez(ROOT/'pares-piloto.npz',**predict_pack(pilot,np.arange(len(pilot['y'])),p))

if __name__=='__main__':
    main()

"""47C estima la corrección temporal en los primeros diez segundos, tras una emisión de 47."""
from functools import lru_cache
from hashlib import sha256
import numpy as np
import torch
from banco47 import ROOT,HERE
from banco45 import load_track
from bosque46 import forest
from senal47 import packet,TICKS
from ciclo47 import predict

PATH = ROOT/'corto47.npz'

def features(e,z):
    if not e or not z or z['m']['at']>e['at']:
        return
    s = packet(z,e['at'])
    if not s:
        return
    i = int(round(2*e['at']))-1
    active = np.flatnonzero(s['live']&(TICKS<=e['at']))
    if len(active)<4 or not s['issued'][i]:
        return
    p = predict(s)
    age = e['at']-e['onset']
    t = e['t90']
    y = s['y'][active]
    a = TICKS[active]-e['onset']
    # Contrastes directos y con cada referencia. El ancla temporal es la propuesta ya emitida.
    v = np.median(y,axis=1)
    v = np.convolve(np.pad(v,1,mode='edge'),[.25,.50,.25],mode='valid')
    idx = np.searchsorted(a,t,side='left').clip(1,len(a)-2)
    early = (v[idx]-v[0])/max(.5,a[idx]-a[0])
    late = (v[-1]-v[idx])/max(.5,a[-1]-a[idx])
    slope = np.diff(v)/np.diff(a)
    last = min(4,len(slope))
    movement = np.r_[slope[:2].mean(),slope[-last:].mean(),slope.std(),slope.max(),
                     slope.min(),np.argmax(slope)/len(slope),v[idx]-v[0],v[-1]-v[idx],
                     early,late,late-early,np.std(y[-1]-y[idx]),np.ptp(y[-1])]
    state = p['mean'][i,:8]
    mature = p['detail'][i,:,:,3]
    return np.r_[t,age,age-t,e.get('interval',0.),movement,state,age-state[5]-t,
                mature.mean(1),mature.std(1)].astype('f')

def train():
    from practica47 import read_rows
    from entrenar46 import fit
    torch.set_num_threads(1)
    samples = []
    for r in read_rows():
        e = r['cuts']['10']['47']
        if not e or not r['T'] or e['at']<r['start']+r['T']:
            continue
        x = features(e,load_track(ROOT/r['series']/(r['key']+'.npz')))
        if x is not None:
            samples.append((x,r['T']-e['t90'],r['seed']))
    x,err,seeds = map(np.asarray,zip(*samples,strict=True))
    # El residuo se limita antes de aprender. Ninguna mano externa interviene en el ajuste.
    params,_ = fit(x,err.clip(-2.,2.),np.ones(len(x),dtype=bool),'c')
    np.savez(PATH,**params,g=np.unique(seeds))
    (ROOT/'corto.sha256').write_text(sha256(PATH.read_bytes()).hexdigest()+'  '+PATH.name+'\n')
    print(len(err),len(set(seeds)),x.shape,flush=True)

@lru_cache(None)
def weights():
    assert sha256(PATH.read_bytes()).hexdigest()==(HERE/'corto.sha256').read_text().split()[0]
    with np.load(PATH,allow_pickle=False) as f:
        return dict(f)

def revise(e,z):
    x = features(e,z)
    if x is None:
        return e
    values = forest(x[None],weights(),'c')[0,:,0]
    offset = np.median(values).clip(-1.25,1.25)
    time = float(e['t90']+offset)
    if time<=0. or time>=min(10.,e['at']-e['onset']):
        return e
    return dict(e,t90=time,instant=e['onset']+time,interval=e['interval']+abs(float(offset)),
                clock47='ajuste de ventana corta')

if __name__=='__main__':
    train()

"""Localizar el cambio en torno al candidato óptico y clasificar su trayectoria."""
from functools import lru_cache
from hashlib import sha256
from pathlib import Path
import numpy as np
from banco47 import ROOT
from senal47 import TICKS
from bosque46 import forest

WEIGHTS = ROOT/'fases.npz'

def features(s,p,v,blind=False):
    i = v['at']*2-1
    if s is None or not s['issued'][i]:
        return
    # Toda referencia a una visita posterior al corte se sustituye por el
    # último valor disponible y se marca como ausente explícitamente.
    age = v['at']-s['m']['onset']
    lag = age-v['t']
    j = int(round(i-2*lag))
    offset = np.array([-12,-8,-4,0,3,6,10,16])
    pos = np.r_[j+offset,i-8,i-4,i]
    mask = (pos>=0)&(pos<=i)
    pos = pos.clip(0,i)
    mask &= s['live'][pos]
    # El reloj solo recibe color medido y relojes previos, sin reposo,
    # ni destino futuro de la curva, ni señal de autorización.
    u = s['y'][:i+1]
    y = (u[pos]+u[(pos-1).clip(0)]+u[(pos-2).clip(0)])/3.
    common = np.column_stack((y[:,:2].mean(1),y[:,2:].mean(1)))
    dif = common-common[3]
    ends = common[-1]-common
    recent = np.arange(max(0,i-15),i+1)
    turn = u[recent]-u[(recent-4).clip(0)]
    gain = np.median(turn,axis=1)
    high = gain.max()
    low = gain.min()
    d = [v[k] for k in ('color','net','amp','rank_rho','early','moving','sigma','agree','p','halt')]
    raw = np.r_[age,lag,v['t'],d,mask,common.ravel(),dif.ravel(),ends.ravel(),
                np.diff(common,axis=0).ravel(),high,low,gain.std(),gain[-4:].mean(),
                s['x'][i,4:16],s['x'][i,16:20]]
    # Para seleccionar la familia del reloj se contrasta la evolución observada
    # con lo que se esperaba ver antes, no con una extrapolación del final.
    state = p['mean'][pos,:5]
    checks = p['detail'][pos]
    err = checks[:,:,:,3].mean(2)
    prior = checks[:,:,:,0].mean(2)
    summaries = np.r_[state.ravel(),err.ravel(),prior.ravel(),
                  p['sd'][i,:5],np.std(checks[:,:,:,3],axis=2).mean(0)]
    if blind:
        summaries[55:121] = 0.
        summaries[-3:] = 0.
    return raw.astype('f'),np.r_[raw,summaries].astype('f')

@lru_cache(None)
def weights():
    digest = Path(__file__).with_name('fases.sha256').read_text().split()[0]
    if sha256(WEIGHTS.read_bytes()).hexdigest()!=digest:
        raise ValueError('Fases distintas de las selladas.')
    with np.load(WEIGHTS,allow_pickle=False) as z:
        return dict(z)

def evaluate(a,b,w):
    kind = forest(b,w,'state').mean(1)
    times = [forest(a,w,key)[:,:,0] for key in ('normal','retoma','frontera','mezcla')]
    return np.column_stack([kind,*[np.median(t,axis=1) for t in times],times[-1].std(1)])

def predict(s,p,views,w,blind=False):
    items = [(v['at'],x) for v in views if (x:=features(s,p,v,blind)) is not None]
    if not items:
        return {}
    a,b = (np.stack([x[j] for k,x in items]) for j in range(2))
    return {k:y.tolist() for (k,x),y in zip(items,evaluate(a,b,w),strict=True)}

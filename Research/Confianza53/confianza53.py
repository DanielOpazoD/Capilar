"""Comparar expertos en el mismo tejido. Las variables con reposo solo llegan al veto."""
from functools import lru_cache
from hashlib import sha256
import numpy as np
from scipy.ndimage import gaussian_filter1d
from reloj49 import forest
from banco53 import HERE,ROOT
from candidato52 import estimate
from forma53 import profiles

NAMES = ('52','continuo','reanuda','temporal','espacial','local','bosque','ajuste','dos tramos')
COLS = ('sd','wide','dev_c','dev_r','width','contrast','strength','kink','drop','amplitude','noise',
        'shine','discord','last','peak','cross','span')

def extract(packets,b):
    ps,initial,base,has = [],[],[],[]
    for m in packets:
        seq = m['calls']
        for p,j in zip(seq,m['ix'],strict=True):
            assert j==len(ps)
            first = seq[0]
            initial.append(m['ix'][0])
            e = m['e51']
            use = e and e['at']<=first['at']+1.e-7
            v = e['t90'] if use else .5*(first['clock']+first['net'])
            ps.append(p)
            base.append(v)
            has.append(float(bool(use)))
    assert len(ps)==len(b['at'])
    initial = np.array(initial)
    delta = b['at']-b['at'][initial]
    span = b['at']-b['onset']
    fit,ages = profiles(b)
    proposal = np.array([[estimate(p,v)[0],p['continuous'],p['resume'],p['age'],
                          p['net'],p['local'],p['clock']] for p,v in zip(ps,base,strict=True)])
    votes = np.array([p['state']+p['seq']+[p[k] for k in COLS] for p in ps])
    clocks = np.c_[proposal,ages]
    mid = np.median(clocks[:,[0,1,3,4,6]],1)
    gaps = clocks-mid[:,None]
    ratio = clocks/np.maximum(1.,mid[:,None])
    # Comparar la trayectoria actual y la anterior en intervalos superpuestos.
    s = gaussian_filter1d(b['dense'].astype(float),1.15,axis=1,mode='nearest')
    dt = (span-.74)/90.
    c = .5*s[:,:,0]+.25*s[:,:,1]+.25*s[:,:,8]
    amp = np.maximum(1.5,c[:,:4].mean(1))
    dc = c/amp[:,None]
    idx = np.arange(len(s))
    phase = []
    for t in [mid,clocks[:,3],clocks[:,2],clocks[:,5],span[initial]-.15,span-.4]:
        offsets = np.rint((t[:,None]-.6+np.array([-.70,-.3,0.,.32,.72]))/dt[:,None]).astype(int).clip(0,90)
        raw = c[idx[:,None],offsets]
        red = s[idx[:,None],offsets,4]
        phase.extend([raw/amp[:,None],np.diff(raw,axis=1),np.ptp(red,1)])
    speed = -np.diff(dc,axis=1)/dt[:,None]
    peak = np.argmax(speed,1)
    energy = np.maximum(0.,speed)
    central = .60+dt*(energy@np.arange(90))/energy.sum(1).clip(.0001)
    # Puntos homólogos de las dos visitas. La diferencia de cambios evita comparar dos ceros de cola.
    last = np.rint((span[initial]-.74)/dt).astype(int).clip(0,90)
    change = s[idx,last]-s[:,-1]
    color = np.c_[change[:,:9],np.ptp(s[:,:,11:14],1),s[:,:5,:5].mean(1),
          (s[:,:4,:5].mean(1)-s[idx,last,:5])-s[initial,:4,:5].mean(1)]
    f = np.c_[clocks,gaps,ratio,base,has,span-mid,span,delta,mid,clocks-clocks[initial],
             votes,votes-votes[initial],fit,b['q'],color,np.stack([central,central-mid,peak*dt,amp],1),
             dc[:,::5],speed[:,::6],np.column_stack(phase)].astype('f')
    guard = np.array([[p[k] for k in ('veto','p','v0','p0','has')] for p in ps])
    # Residuos del color anterior al contacto en el centro y el tejido adyacente.
    g = b['g'][:,0].reshape(len(ps),3,2,282)
    sample = np.r_[54:108:6,108:162:6,162:216:6,216:270:6,270:282]
    ref = g[:,:,:,sample].reshape(len(ps),3,-1)
    veto = np.c_[f,guard,guard-guard[initial],ref[:,0],ref.min(1),ref.max(1)].astype('f')
    assert np.isfinite(f).all() and np.isfinite(veto).all()
    return dict(t=clocks,x=f,v=veto)

@lru_cache(None)
def load():
    h,file = (HERE/'pesos.sha256').read_text().split()
    path = ROOT/file
    if sha256(path.read_bytes()).hexdigest()!=h:
        raise ValueError('Pesos incorrectos de 53')
    with np.load(path,allow_pickle=False) as a:
        return dict(a)

def combine(t,qualities,offset):
    n = len(NAMES)
    # La salida del bosque puntúa el acierto y el error de cada reloj conjuntamente.
    hit = qualities[:,:n]
    risk = qualities[:,n:2*n]
    score = hit-.34*risk
    logits = np.exp((score-score.max(1,keepdims=True))*14.)
    weights = logits/logits.sum(1,keepdims=True)
    ranked = (weights*t).sum(1)
    winner = score.argmax(1)
    direct = t[:,0]+np.median(offset,1)
    mixed = .55*direct+.45*ranked
    return dict(hit=hit,risk=risk,weights=weights,ranked=ranked,winner=winner,direct=direct,
        value=mixed,spread=np.std(offset,1),resume=qualities[:,-1])

def assess(d,params):
    x = d['x']
    quality = forest(x,params,'q').mean(1)
    offset = forest(x,params,'r')
    z = combine(d['t'],quality,offset)
    return dict(z,accept=forest(d['v'],params,'a').mean(1))

def anticipate(d,z):
    t = d['t']
    return np.c_[d['x'],z['hit'],z['risk'],z['weights'],z['spread'],z['resume'],
                  z['value']-t[:,0],z['direct']-z['ranked']].astype('f')

def scores(d,params):
    z = assess(d,params)
    future = forest(anticipate(d,z),params,'w').mean(1)
    return dict(z,change=future[:,0],worth=future[:,1],confidence=future[:,2],t=d['t'])

def evaluate(packets,b,params=None):
    if b is None:
        for m in packets:
            m['trust'] = []
        return
    out = scores(extract(packets,b),load() if params is None else params)
    for m in packets:
        m['trust'] = [{k:x[j].tolist() for k,x in out.items()} for j in m['ix']]

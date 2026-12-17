"""Comparar cada propuesta temporal con su propio entorno óptico sobre el pulpejo."""
import numpy as np
from scipy.ndimage import gaussian_filter1d
from candidato53 import CLOCKS,clock
from confianza53 import COLS

NAMES = CLOCKS+('mezcla 53',)
N = len(NAMES)
BASE = N-1
BAND = [.08,.22,.40,.70,1.20,2.]
CORE = [0,1,3,4,9,10]

def features(ms,images):
    # Todas las referencias temporales proceden del corte actual o de visitas previas.
    first,previous,proposal,phase,health,guard,old = [],[],[],[],[],[],[]
    for m in ms:
        start = len(first)
        for p,u in zip(m['calls'],m['trust'],strict=True):
            c = u['council']
            first.append(start)
            previous.append(max(start,len(first)-2))
            proposal.append([*u['t'],u['phase'][0],clock(p,u)[0]])
            phase.append(u['phase'])
            health.append([*p['state'],*p['seq'],*[p[k] for k in COLS],
                 p['raw'],p['spread'],p['prior'],p['peak'],u['gap'],u['resume'],u['spread'],
                 c['advantage'],c['median'],c['blend'],u['variation'],u['noise']])
            old.append(u['hit']+u['risk']+c['weights'])
            guard.append([p['veto'],p['p'],p['v0'],p['p0'],p['has'],u['accept']])
    first,previous = np.array(first),np.array(previous)
    clocks = np.array(proposal)
    status,stage,past = np.array(health),np.array(phase),np.array(old)
    span = status[:,9+len(COLS)]
    assert len(images)==len(span) and span.min()>1. and span.max()<=10.001
    times = np.clip(clocks,.01,span[:,None])
    center = times[:,-1:]
    ahead = times-center
    early = times-times[first]
    last = times-times[previous]
    step = (span-.74)/90.
    t = .60+step[:,None]*np.arange(91)
    z = gaussian_filter1d(np.asarray(images,dtype=float),1.15,axis=1,mode='nearest')
    c = .5*z[:,:,0]+.2*z[:,:,1]+.15*z[:,:,7]+.15*z[:,:,8]
    amp = np.maximum(1.5,c[:,:4].mean(1,keepdims=True))
    residual = c/amp
    red = z[:,:,4]/amp
    center_edge = (z[:,:,7]-z[:,:,8])/amp
    rg = (z[:,:,2]-z[:,:,3])/amp
    speed = -np.gradient(residual,axis=1)/step[:,None]
    # Se confrontan el contraste y la intensidad acromática sin tomar el reposo como asíntota.
    channels = np.stack([residual,red,rg,center_edge,z[:,:,6]/amp,z[:,:,9]/amp,z[:,:,10]/amp],axis=2)
    idx = np.arange(len(span))[:,None]
    loc = (times-.60)/step[:,None]
    def point(m,tau=0.):
        x = np.clip(loc+tau/step[:,None],0.,90.)
        i = np.floor(x).astype(int)
        w = x-i
        if m.ndim==3:
            w = w[:,:,None]
        return (1.-w)*m[idx,i]+w*m[idx,np.minimum(i+1,90)]
    here = point(channels)
    v = [here]
    for dt in (.30,.72,1.35):
        left = point(channels,-dt)
        right = point(channels,dt)
        v.extend([left-here,here-right])
    v.extend([(point(speed,s))[:,:,None] for s in [-.60,0.,.60]])
    # Cuánta variación explicaría todavía cada reloj y cuánta queda en la cola.
    active = t[:,None,:]>times[:,:,None]+.1
    def tail(m):
        return (active*m[:,None,:]).sum(2)/active.sum(2).clip(1.)
    rivals = times[:,None,CORE]
    dist = times[:,:,None]-rivals
    weight = np.concatenate([past[:,18:],np.zeros((len(times),1))],1)
    context = np.stack([times,ahead,span[:,None]-times,early,last,clocks-times,
           abs(ahead),times/times[:,[BASE]].clip(.5),dist.mean(2),abs(dist).min(2),np.mean(abs(dist),2),
           np.mean(abs(dist)<.35,2),np.mean(abs(dist)<.70,2),tail(residual),
           tail(np.abs(speed)),tail(speed),tail(np.abs(red)),tail(np.abs(center_edge)),weight],2)
    local = np.concatenate([context,*v],2)
    anchor = local[:,BASE]
    spread = np.stack([np.ptp(times[:,CORE],1),np.ptp(times,1),np.std(times[:,CORE],1),
          np.median(times[:,CORE],1),np.percentile(abs(dist[:,BASE]),75,axis=1),
          np.std(early[:,CORE],1),np.std(last[:,CORE],1),amp[:,0]],1)
    shared = np.c_[status,stage,clocks,ahead,spread,early,last,stage-stage[first],
                past[:,:9],past[:,9:18],stage[:,0,None]-times,anchor[:,16:43],
                residual[:,::6],red[:,::10],center_edge[:,::10]].astype('f')
    return dict(times=times,x=shared,local=local.astype('f'),image=channels.astype('f'),
         span=span,guard=np.array(guard),first=first)

def candidates(d,ii):
    # Una fila por reloj, con identidad, observación local y diferencia respecto del consenso actual.
    x = d['local'][ii]
    onehot = np.broadcast_to(np.eye(N,dtype='f'),(len(ii),N,N))
    base = np.broadcast_to(d['x'][ii,None,:48],(len(ii),N,48))
    return np.concatenate([onehot,base,x,x-x[:,BASE:BASE+1]],2).reshape(len(ii)*N,-1)

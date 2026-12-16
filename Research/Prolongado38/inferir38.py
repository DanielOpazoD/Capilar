"""Estimadores de tiempo sin acceso al generador, nombre, etiqueta ni duración real del relleno."""
import numpy as np
import torch
from observar38 import AXIS
from datos38 import colors
import fraccion38 as frac
import fase38 as phase
from inferir37 import crossing
from inferir36 import score


def change_speed(x,s):
    # t' = s*t. Se impide interpolar más allá de la última observación.
    p = (AXIS/s-.25)*5.
    i = np.floor(p).astype(int).clip(0,len(AXIS)-2)
    v = (p-i).clip(0.,1.).astype('f')
    m = x[:,:,-1]
    a = (1.-v)*m[:,i]
    b = v*m[:,i+1]
    t = AXIS/s
    support = ((a+b>.68)&(t[None]<=(m*AXIS).max(1)[:,None]+1.e-5)&(p>=0.))
    y = (x[:,i]*a[:,:,None]+x[:,i+1]*b[:,:,None])/(a+b).clip(.68)[:,:,None]
    y[:,:,-1] = support
    return y*support[:,:,None]


@torch.inference_mode()
def by_fraction(z,m,seeds=frac.SEEDS):
    means,medians,stages,debt,unseen,spreads = [],[],[],[],[],[]
    for seed in seeds:
        net,mu,sd = frac.network(seed)
        v = ((z-mu)/sd).clamp(-6.,6.)*m[:,:,None]
        u,mask,end = frac.resample(v,m,(m*net.axis).amax(1),net.axis,net.fraction)
        logits,stage,logd,future = net(u,mask)
        p = logits.softmax(1)
        times = end[:,None]*net.fraction
        center = (times*p).sum(1)
        means.append(center.numpy())
        medians.append(np.array([np.interp(.5,np.cumsum(probs),t)-t[0]*.5
                                 for probs,t in zip(p.numpy(),times.numpy())]))
        spreads.append(((times-center[:,None]).square()*p).sum(1).sqrt().numpy())
        stages.append(stage.numpy())
        debt.append(logd.numpy())
        unseen.append(future.sigmoid().numpy())
    out = []
    for i,ok in enumerate(mask.numpy()>.5):
        s = times.numpy()[i,ok]
        a = crossing(s,np.mean(stages,0)[i,ok])
        b = crossing(s,-np.mean(debt,0)[i,ok]-np.log(10.))
        mv = float(np.mean(medians,0)[i])
        out.append(dict(fraction=.5*(mv+float(np.mean(means,0)[i])),
                        frac_phase=a,frac_debt=b,frac_future=float(np.mean(unseen,0)[i]),
                        frac_sd=float(np.mean(spreads,0)[i]),frac_seeds=float(np.std(means,0)[i])))
    return out


@torch.inference_mode()
def by_phase(z,m,seeds=phase.SEEDS):
    views = []
    for seed in seeds:
        net,mu,sd = phase.network(seed)
        v = ((z-mu)/sd).clamp(-6.,6.)*m[:,:,None]
        views.append(torch.stack(net(v,m),2).numpy())
    comb = np.mean(views,0)
    out = []
    for i,ok in enumerate(m.numpy()>.5):
        t = AXIS[ok].astype(float)
        phi,logd,post = comb[i,ok].T
        estimates = t*np.exp(-phi.clip(-1.,3.))
        last = estimates[t>t[-1]-1.6]
        early = estimates[t>t[-1]-3.5]
        out.append(dict(phase=float(np.median(last)),phase_history=float(np.median(early)),
                        phase_std=float(np.std(early)),phase_debt=crossing(t,-logd-np.log(10.)),
                        phase_pass=crossing(t,post),phase_zero=crossing(t,phi),
                        phase_last=float(np.median(logd[-3:])),phase_conf=float(np.median(post[-3:]))))
    return out


@torch.inference_mode()
def clocks(x,*,fractions=frac.SEEDS,phases=phase.SEEDS):
    z = torch.from_numpy(colors(x))
    m = torch.from_numpy(x[:,:,-1].copy())
    records = by_fraction(z,m,fractions)
    if phases:
        for target,fields in zip(records,by_phase(z,m,phases),strict=True):
            target.update(fields)
    compact = change_speed(x,.68)
    q = score(compact[:,:106])
    for i,r in enumerate(records):
        r['compact'] = float(.5*(q['history'][i]+q['time'][i])/.68)
        r['end'] = float((AXIS*x[i,:,-1]).max())
        if not np.isfinite(list(r.values())).all():
            raise ValueError('Reloj no finito')
    return records

"""Indicadores de cruce y de cambio con identidad bloqueada."""
import numpy as np
from optica45 import photo,END,upto
from red45 import predict,pair
from evidencia43 import crossing


def profiles(p,end,folder='modelos'):
    if not p:
        return {}
    m = p['m']
    ticks = range(m['at'],min(39,int(end+1.e-7))+1)
    visits = []
    mask = []
    for tick in ticks:
        i = upto(p,tick)
        if len(i)<13 or tick-m['onset']-END[i[-1]]>.9:
            continue
        visits.append((tick,i))
        mask.append(p['mask']&(END+m['onset']<=tick+1.e-7))
    if not visits:
        return {}
    pred = predict(p['x'],np.stack(mask),folder)
    # Ambas ventanas usan la misma plantilla. Jamás se completa un hueco.
    starts = []
    ends = []
    for tick,i in visits:
        series = p['x'][i]
        starts.append(series)
        ends.append(np.broadcast_to(series[-4:].mean(0),series.shape))
    changes = pair(np.concatenate(starts),np.concatenate(ends),folder)
    pos = 0
    out = {}
    for j,(tick,i) in enumerate(visits):
        z = pred[j,i,:]
        x = p['x'][i]
        t = p['actual'][i]
        d,s,prob,moving,empty,halt,sd = z.T
        delta,err,scatter = changes[pos:pos+len(i)].T
        pos += len(i)
        tau = crossing(t,d,.10)
        q = crossing(t,1.-prob,.50)
        # Diferencia entre la fecha sugerida y la observación actual. Sólo se
        # puede probar avance más allá de un punto al tener muestras posteriores.
        tail = slice(-4,None)
        ref = np.median(x[tail],0)
        raw = x-ref
        # 20+4*j+1 corresponde a ln(G/R) respecto a la primera vista.
        core,edge,field,tip,top,bottom,left,right,near,far = raw[:,21:60:4].T
        info = np.column_stack([t,d,prob,delta,err,scatter,core,edge,field,tip,
                                near,far,raw[:,31],moving,halt,sd])
        out[str(tick)] = dict(cross=tau,prob_t=q,early=float(np.median(d[:4])),
                 now=float(np.median(d[tail])),p=float(np.mean(prob[tail])),
                 sigma=float(np.mean(s[tail])),unc=float(np.mean(sd[tail])),
                 halt=float(np.mean(halt[tail])),moving=float(np.mean(moving[tail])),
                 empty=float(np.mean(empty[tail])),support=float(len(i)/(1+i[-1]-i[0])),
                 first=float(t[0]),last=float(t[-1]),gap=float(max(np.diff(t))),
                 amp=float(np.median(field[:4])),core=float(np.median(core[:4])),
                 tip=float(np.median(tip[:4])),info=info.astype('f'))
    return out


def proof(z,at):
    a = z['info']
    t = a[:,0]
    valid = (t>=at-.85)&(t<=at+.85)&(t<=t[-1]-1.50)
    if valid.sum()<3:
        return None
    v = np.median(a[valid],0)
    return dict(zip(('t','d','p','delta','err','scatter','core','edge','field','tip','near','far',
                     'chroma','moving','halt','unc'),map(float,v)))

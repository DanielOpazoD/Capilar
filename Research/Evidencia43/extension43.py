"""43+ · Segundo protocolo. El primer examen se usa para investigar fallos, la réplica para evaluar."""
import numpy as np
from politica43 import decision,visit,config,clock,aligned,check,spread,conflict,UNKNOWN,DONE
from reloj43 import predictors
from analizar43 import observations
from anclas43 import same_track


def local_progress(x,t):
    z = x['inc']
    # Medir desde antes del cruce propuesto aunque aún no hubiera una visita agendada.
    idx = (z[:,0]>=max(1.,t-3.5))&(z[:,0]<=t-1.)
    if idx.sum()<4:
        return False
    return (np.median(z[idx,1]-.25*z[idx,2])>.05 and
            np.median(z[idx,3])>.025*x['light']['exc'])


def outstanding(x,history):
    # Una visita creíble encontró que el color no retornó al reposo.
    # Sólo levantar ese veto si la misma zona cambió después, dentro de la vista actual.
    z = x.get('inc')
    if z is None or not len(z):
        return False
    for a in history:
        if (not a.get('signal') or not a.get('other') or a['rest'] is None
                or a['light']['exc']<.05 or a['rest']<=.12*a['light']['exc']
                or a['signal']['passage']<.80 or a['color']['done']<.80
                or a['net']['done']<.80 or not a.get('baseline') or not len(a.get('inc',()))
                or not same_track(a,x)):
            continue
        t = a['m']['onset']+float(a['inc'][-1,0])-x['m']['onset']
        i = np.argmin(abs(z[:,0]-t))
        if abs(z[i,0]-t)>.26 or z[i,1]-z[i,2]<.05:
            return True
    return False


def augmented(x,history,cfg):
    v = decision(x,history,cfg,'43')
    if v['state'] not in (UNKNOWN,DONE) or not history or not aligned(history[-1],x):
        return v
    c,n,p,s = (x[k] for k in ('color','net','light','signal'))
    if not s or not x.get('other') or p['exc']<=.04:
        return v
    # El color previo se usa exclusivamente para rechazar un déficit residual positivo.
    if (x['rest'] is not None and x['rest']>.12*p['exc']) or outstanding(x,history):
        if v['state']==DONE:
            return dict(v,state=UNKNOWN,reason='color aún alejado del reposo',event=None)
        return v
    if v['event'] or conflict(x):
        return v
    a = history[-1]
    h = check(x,a,history)
    if not h:
        return v
    beta = cfg['prior']['beta']
    t = clock(x,beta)
    if not .25<t<p['end']-.25:
        return v
    # Si el cruce fue muy temprano, la referencia de 0,65 a 1,65 s puede incluirlo.
    # Recuperar solo lecturas que 41C ya admitía y con las tres estimaciones bajas.
    old = visit(x,a,cfg['prior'])
    if (old['event'] and t<4. and max(c['t'],n['tt'])<4.5 and h['debt']<.06
            and s['passage']>.85 and s['late']<.06 and max(n['debt'],c['debt'])<.07):
        reason = 'cruce temprano corroborado'
        return dict(old,reason=reason,event=dict(old['event'],branch=reason,motion=h))
    b = a.get('signal')
    q = x['q']
    if not (b and p['exc']>.05 and p['support']>.8 and x['rest'] is not None and
            abs(x['rest'])<.085*p['exc'] and q['glareBody']<.08 and q['glare']<.09 and
            q['signal']>3.5 and q['witness']>2.5 and n['done']>.80 and c['done']>.85 and
            c['low']>.70 and c['absent']<.10 and s['absence']<.12 and s['early']>.28 and
            s['t90'] and s['passage']>.90 and s['late']<.065 and s['conf']>.56 and
            s['rebound']<.1 and s['support']>=5 and b['passage']>.62 and a['net']['done']>.48 and
            a['color']['done']>.50 and max(c['debt'],n['debt'])<.065 and
            abs(c['gap'])<.085*p['exc'] and c['optical_sd']<.12*p['exc'] and
            p['end']-t<8. and abs(t-c['t'])<1.9 and abs(n['tt']-c['t'])<2.0 and
            spread(x,t)<1.0 and h['debt']<.13 and local_progress(x,t)):
        return v
    _,z = predictors(x,beta)
    tr = t+float(np.clip(z@cfg['beta'],-1.5,1.5))
    if not .25<tr<p['end']-.25:
        return v
    m = x['m']
    w = spread(x,tr)
    branch = 'cambio local antes del cruce'
    e = dict(at=m['tick'],t90=tr,instant=m['onset']+tr,onset=m['onset'],contact=m['contact'],
             radius=m['radius_px'],branch=branch,interval=w*cfg['temporal']['factor'],spread=w,
             color=v['color'],level=s['d'],cross=s['t90'],motion=h)
    return dict(v,reason=branch,state=DONE,event=e)


def extended(seq,cfg):
    history = []
    for x in seq:
        v = augmented(x,history,cfg)
        yield v
        if v['event']:
            break
        if 'net' in x:
            history.append(x)


def inspect_plus(t,im,precise,rest):
    return list(extended(observations(t,im,precise,rest),config()))

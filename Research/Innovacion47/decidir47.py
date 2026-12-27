"""Un cierre irreversible. Los errores del pronóstico seleccionan el reloj óptico."""
import numpy as np
from pronostico47 import signed
from senal47 import TICKS

def compare(s,p,v,phase,blind=False):
    i = v['at']*2-1
    if not s or not phase or not s['issued'][i] or i<8:
        return
    obs = signed(s,p,i)
    if not obs or not s['issued'][i-4:i+1].all():
        return
    if blind:
        obs.update(err=0.,surprise=0.,maximum=0.,disagree=0.)
    # Control de deriva de luminancia en la zona de contacto y en la falange.
    x = s['x'][:,4:16:3]/7.
    glare = float(abs(x[i]-x[i-4]).max())
    z = p['mean'][i-2:i+1].mean(0)
    # Revisar divergencias tras la primera fecha óptica. Integrar el signo
    # sobre visitas distintas y limitar el peso de un solo salto.
    start = max(8,min(i,int(round((v['t']+s['m']['onset'])*2-1))))
    q = p['detail'][start:i+1,2,:,3].mean(1).clip(-2.,2.)
    late = float(np.mean(q[-6:])) if not blind else 0.
    total = float(np.mean(q)) if not blind else 0.
    lag = v['at']-s['m']['onset']-v['t']
    return dict(**obs,blind=blind,glare=glare,phase=phase,late=late,total=total,lag=lag,gate=float(z[8]),deficit=float(z[9]),
                cross=float(z[2]),empty=float(z[3]),age=v['at']-s['m']['onset'])

def optical(v):
    return (v['loc']<=.50 and v['onset']<=.16 and v['support']>=.65
            and v['rank_rho']>.35 and v['amp']>.045 and v['early']>.20)

def valid_clock(v,a):
    return (a and optical(v) and v['t']>5. and a['age']>7.5 and
            a['glare']<.085 and a['maximum']<6. and a['err']<2.1)

def stamp(v,a,original=None,mode=1):
    # Estos expertos se ajustan con señal observada posretirada. Las previsiones
    # pendientes y los datos de reposo no pueden aportar un segundo al tiempo.
    normal,resume,plateau,other,cn,cw,cf,cm,sd = a['phase']
    old = original['t90'] if original else v['t']+.55*cm
    via = 'heredado' if original else 'mezcla'
    t = old
    if mode and resume>=.18 and resume>=.7*normal and a['lag']>=3.:
        t = .55*old+.45*(v['t']+cw)
        via = 'posible reanudación'
    elif mode and normal>=plateau and normal>1.60*resume and normal>.20 and (
           mode==2 or (resume<.18 and a['lag']<15. and (a['blind'] or (a['late']>.12 and a['total']>.05)))):
        t = v['t']
        via = 'avance sostenido'
    if not 4.5<t<a['age']-.35 or abs(t-old)>3.5:
        t,via = old,('heredado' if original else 'mezcla')
    return float(t),via,float(sd)

def revise(original,v,a,mode=1):
    if (not original or original['t90']<=5. or not valid_clock(v,a) or
            abs(v['t']-original['t90'])>4. or v['at']!=original['at']):
        return original
    t,via,sd = stamp(v,a,original,mode)
    if t>=original['at']-original['onset']-.25:
        return original
    return dict(original,t90=t,instant=original['onset']+t,clock47=via,
                interval=max(original['interval'],2.65*sd))

def extra(v,a,cut,mode):
    if not valid_clock(v,a):
        return False
    # Sin conclusión en un pulpejo apagado ni durante una discrepancia grande.
    if not (v['score']>.55 and a['cross']>.38 and a['empty']<.05 and a['err']<1.9
            and a['progress']>-.10 and a['age']-v['t']>=2.):
        return False
    if mode==1 and (v['agree']>2.5 or a['lag']>18. or a['phase'][3]>.50):
        return False
    return bool(v['tone'] is not None and -.08<v['tone']<.055 and v['veto']
                  and a['gate']>=cut)

def event(original,views,s,p,phases,blind=False,cut=.95,low=0.,mode=1):
    if not s:
        return original
    obs = {v['at']:v for v in views}
    old = original['at'] if original else None
    for at in sorted(set(obs)|({old} if original else set())):
        v = obs.get(at)
        a = compare(s,p,v,phases.get(at),blind) if v else None
        if at==old:
            if not (original['t90']>5. and a and s['has'] and a['gate']<low):
                return revise(original,v,a,mode)
        if not s['has'] or not extra(v,a,cut,mode):
            continue
        t,via,sd = stamp(v,a,None,mode)
        if t<5. or t>=a['age']-.5:
            continue
        m = s['m']
        spread = max(.8,sd,float(p['mean'][at*2-1,6]))
        return dict(at=at,t90=t,onset=m['onset'],instant=m['onset']+t,
                    radius=m['radius'],contact=m['contact'],branch='continuidad óptica',
                    clock47=via,spread=spread,interval=2.65*spread)
    return None

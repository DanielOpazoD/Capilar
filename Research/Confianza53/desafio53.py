"""Prueba adicional propuesta por Fable. No modifica el desarrollo ni los tres bancos principales."""
from hashlib import sha256
import numpy as np
from scipy.optimize import brentq

def challenge(seed,a,cam):
    rng = np.random.default_rng([53129,seed])
    def plateau(level,smooth):
        s = float(brentq(lambda t:float(cam.baseline(t,a))-level,0.,a['duration']*1.85))
        h = min(s*.35,float(rng.uniform(.26,.58))) if smooth else 0.
        pos = level<.10
        r = dict(a,variant='frontera' if pos else 'parcial',group='frontera' if pos else 'parcial',
               level=level,stop=s,split=s-h,ramp=h,smooth=False,resume=s+a['delay']-h,T=None)
        if pos:
            r['T'] = float(brentq(lambda t:float(cam.profile(t,r))-.1,0.,s+h))
        return r
    u = float(rng.uniform(.001,.015))
    # Tres detenciones, una trayectoria que cruzaría pasados 10 s y un cierre apenas por encima.
    for j,r in enumerate([plateau(.10+u,False),plateau(.10+u,True),
        plateau(float(rng.uniform(.116,.15)),bool(seed%2)),
        dict(a,variant='activo',group='parcial',T=None,duration=float(rng.uniform(10.02,12.))),
        plateau(.10-u,bool(seed%2))]):
        assert (r['T']<10. and abs(cam.profile(r['T'],r)-.10)<1.e-6) if r['T'] else cam.profile(10.,r)>.10
        yield dict(r,key=sha256(f'reto53/{seed}/{j}'.encode()).hexdigest()[:24])

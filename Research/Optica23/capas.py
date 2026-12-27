"""Contrafactual geométrico ideal. Nunca se utiliza en el lector."""
import json
from pathlib import Path
import numpy as np
from banco import design
from escena import LIGHT
from fisica import unit, rotation, lighting, remaining, tissue, encode


def separate(cfg):
    # Un solo punto de la superficie. Vista conocida, sin oclusión ni ruido.
    rot = rotation(cfg.get('yaw',0),cfg['pitch'],cfg['roll'])
    n = rot @ [0,0,-1.]
    origin = np.array([-5.8 if cfg['neighbor'] else 0,-12.,127.])
    view = -unit(origin+6.6*n)
    diff, spec, path = lighting(n,view,LIGHT)
    ref = cfg['t90']
    u = np.linspace(0,1,2001)
    g = diff*tissue(.045-.037*u,cfg['pigment'],path,cfg['sat'])[:,1]+.052*spec
    # Invertir señal -> déficit y luego déficit -> tiempo. El extremo final
    # es aquí la asíntota real, incluso si un vídeo hubiera terminado antes.
    t = np.linspace(0,3*ref,5001)
    deficit = remaining(t,ref,cfg['shape'])

    def crossing(signal, delay=0):
        initial = np.interp(np.interp(delay,t,deficit),u,signal)
        at90 = signal[0]+.1*(initial-signal[0])
        level = np.interp(at90,signal,u)
        return float(np.interp(level,deficit[::-1],t[::-1]))

    return dict(blood=crossing(u),linear=crossing(g),srgb=crossing(encode(g)),
                visible=crossing(encode(g),.25),density=crossing(np.log(g)))


if __name__=='__main__':
    rows = [r for r in design('prueba') if r['variant'] in ('base','giro','pigmento')]
    comparisons = [separate(r['cfg']) for r in rows]
    result = {}
    for key in comparisons[0]:
        errors = np.array([c[key]-r['cfg']['t90'] for c,r in zip(comparisons,rows)])
        result[key] = dict(n=len(errors),bias=round(float(np.mean(errors)),5),
                           mae=round(float(np.mean(abs(errors))),5),
                           maxError=round(float(np.max(abs(errors))),5))
    print(result)
    Path('capas.json').write_text(json.dumps(result,indent=2)+'\n')

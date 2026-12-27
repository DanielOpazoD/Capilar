"""Lector local de un archivo. Se vuelve a tomar cada decisión a partir de sus cuadros."""
import argparse
from pathlib import Path
import json
import cv2
import numpy as np
import torch
from inferir37 import initial_frame
from observar38 import decode,observe
from prefijos39 import prefixes
from observar39 import snapshots
from politica39 import policy,lock,reason,pair,candidates,revisit


def view(m,x,rest,tick):
    node = snapshots([(dict(m,tick=tick),x,rest)])[0]
    return node,candidates([[node]])[0][0]


def inspect(t,im,precise,rest,cfg):
    previous = None
    cause = 'falta tiempo observable'
    for tick,m,x in prefixes(t,im,precise):
        if x is None:
            if previous is None:
                cause = m.get('reason','no se pudo seguir el pulpejo')
            continue
        node,b = view(m,x,rest,tick)
        q = pair(previous,b)
        if q is not None:
            out = lock(q,cfg)
            if out:
                return out
            cause = reason(q,cfg) or 'estimación fuera de la zona observada'
        else:
            cause = 'faltan dos observaciones concordantes del mismo pulpejo'
        previous = b
        if not revisit(node) or t[-1]+1.e-7<tick+1:
            continue
        n = np.searchsorted(t,tick+1+1.e-7,side='right')
        newer,y = observe(t[:n],im[:n],precise[:n])
        if y is not None:
            _,c = view(newer,y,rest,tick+1)
            q = pair(b,c)
            if q is not None:
                out = lock(q,cfg)
                if out:
                    return out
                cause = reason(q,cfg) or 'estimación fuera de la zona observada'
    return dict(reason=cause)


def read(path,strict=False):
    cfg = policy()['strict' if strict else 'main']
    base = dict(experimental=True,estado='sin cifra',modo='estricto' if strict else 'principal',
                aviso='Prueba en simulaciones. Sin validación clínica ni indicación para detener la grabación.')
    if not Path(path).is_file():
        return dict(base,motivo='archivo inexistente')
    try:
        data = decode(path)
        out = inspect(*data,initial_frame(path),cfg)
    except (ValueError,cv2.error):
        return dict(base,motivo='video o reloj de cuadros no válido')
    if 'reason' in out:
        return dict(base,motivo=out['reason'])
    t,w = out['t90'],out['interval']
    return dict(base,estado='estimación experimental',t90_s=t,retirada_s=out['onset'],
                cruce_en_archivo_s=out['instant'],confirmacion_en_archivo_s=out['at'],
                espera_estimada_s=out['at']-out['instant'],contacto_xy_90x160=out['contact'],
                banda_descriptiva_s=[max(0.,t-w),t+w])


def describe(r):
    if 't90_s' not in r:
        return 'Sin cifra. Motivo probable — '+r['motivo']+'.'
    def sec(x):
        return f'{x:.2f}'.replace('.',',')+' s'
    lo,hi = r['banda_descriptiva_s']
    return '\n'.join(['T90 estimado del pulpejo     '+sec(r['t90_s']),
                      'Banda orientativa            '+sec(lo)+' a '+sec(hi),'',
                      'Momentos dentro del archivo',
                      'Comienzo de retirada         '+sec(r['retirada_s']),
                      'Recuperación del 90 %        '+sec(r['cruce_en_archivo_s']),
                      'Cifra fijada desde           '+sec(r['confirmacion_en_archivo_s']),'',
                      'Los cuadros posteriores no corrigen la primera cifra confirmada.',
                      'La banda se ajustó en simulaciones y puede fallar en videos reales.'])


if __name__=='__main__':
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('archivo',type=Path)
    cli.add_argument('--estricto',action='store_true')
    cli.add_argument('--texto',action='store_true')
    args = cli.parse_args()
    torch.set_num_threads(1)
    r = read(args.archivo,strict=args.estricto)
    print(describe(r) if args.texto else json.dumps(r,allow_nan=False,indent=2,ensure_ascii=False))

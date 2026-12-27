"""Capilar 44. Lector local de laboratorio. Sin indicaciones clínicas."""
import argparse
import json
from pathlib import Path
import cv2
import numpy as np
import torch
from banco43 import decode,initial_frame
from politica41 import LABELS,UNKNOWN
from comparar44 import cached
from estable44 import read as track
from ventanas44 import packet,windows
from consistencia44 import gates
from politica44 import timeline,config


def process(t,im,precise,rest,cfg):
    z = track(t,im,precise,rest)
    seq = cached(t,im,precise,rest)
    for x in seq:
        if 'inc' in x:
            x['inc'] = np.asarray(x['inc'],dtype='f').reshape(-1,4)
    observed = windows(packet(z),t[-1])
    return list(timeline(seq,observed,gates(z,t[-1]),cfg))


def inspect(t,im,precise,rest,cfg=None):
    cfg = cfg or config()
    if not len(t) or t[-1]<7. or not np.all(np.isfinite(t)) or np.any(np.diff(t)<=0.):
        return []
    # Verificar el cierre con el prefijo exacto. La salida pública se calcula
    # con ese prefijo aun si cambió el tamaño del lote de la red.
    visits = process(t,im,precise,rest,cfg)
    if visits and visits[-1]['event']:
        k = visits[-1]['at']
        n = np.searchsorted(t,k+1.e-7,side='right')
        if n<len(t):
            again = process(t[:n],im[:n],precise[:n],rest,cfg)
            a,b = visits[-1]['event'],again[-1]['event'] if again else None
            if not b or any(a[i]!=b[i] for i in ('contact','at','onset','branch')) or abs(b['t90']-a['t90'])>.0001:
                visits[-1] = dict(visits[-1],event=None,state=UNKNOWN,reason='cierre no reproducible')
            else:
                visits = again
    return visits


def read(path):
    out = dict(experimental=True,modo='44',estado=LABELS[UNKNOWN],
               aviso='Solo investigación en simulaciones. Sin validación clínica.')
    if not Path(path).is_file():
        return dict(out,motivo='archivo inexistente')
    cfg = config()
    try:
        visits = inspect(*decode(path),initial_frame(path),cfg)
    except (ValueError,cv2.error,IndexError):
        return dict(out,motivo='archivo o marcas de tiempo ilegibles')
    if not visits:
        return dict(out,motivo='sin visitas evaluables desde el segundo 7')
    last = visits[-1]
    out.update(estado=LABELS[last['state']],motivo=last['reason'],observado_hasta_s=last['at'],
               historia=[dict(instante_s=x['at'],estado=LABELS[x['state']],motivo=x['reason']) for x in visits])
    e = last['event']
    if e:
        t,w = e['t90'],e['interval']
        out.update(t90_s=t,retirada_s=e['onset'],cruce_en_archivo_s=e['instant'],
                   confirmacion_en_archivo_s=e['at'],contacto_xy_90x160=e['contact'],
                   via=e['branch'],banda_descriptiva_s=[max(0.,t-w),t+w])
        if e['branch']=='rápido':
            out['manos_calibracion_rapida'] = cfg['calibration']['hands']
    return out


if __name__=='__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('archivo',type=Path)
    torch.set_num_threads(1)
    print(json.dumps(read(parser.parse_args().archivo),allow_nan=False,indent=2,ensure_ascii=False))

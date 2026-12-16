"""Capilar 45. Lector local de laboratorio. Sin indicaciones clínicas."""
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
from entradas45 import convert,extract
from politica45 import config,process,SLOW


def process_video(t,im,precise,rest,cfg):
    seq = convert(cached(t,im,precise,rest))
    z = track(t,im,precise,rest)
    return process(seq,extract(seq,z,t[-1]),cfg)


def inspect(t,im,precise,rest,cfg=None):
    cfg = cfg or config()
    if not len(t) or t[-1]<7. or not np.all(np.isfinite(t)) or np.any(np.diff(t)<=0.):
        return []
    # Verificar el cierre con el prefijo exacto. La salida pública se calcula
    # con ese prefijo aun si cambió el tamaño del lote de la red.
    visits = process_video(t,im,precise,rest,cfg)
    if visits and visits[-1]['event']:
        k = visits[-1]['at']
        n = np.searchsorted(t,k+1.e-7,side='right')
        if n<len(t):
            again = process_video(t[:n],im[:n],precise[:n],rest,cfg)
            a,b = visits[-1]['event'],again[-1]['event'] if again else None
            if not b or any(a[i]!=b[i] for i in ('contact','at','onset','branch')) or abs(b['t90']-a['t90'])>.0001:
                visits[-1] = dict(visits[-1],event=None,state=UNKNOWN,reason='cierre no reproducible')
            else:
                visits = again
    return visits


def read(path):
    out = dict(experimental=True,modo='45',estado=LABELS[UNKNOWN],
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
            out['manos_calibracion_rapida'] = cfg['previous']['calibration']['hands']
        if e['branch']==SLOW:
            out['manos_calibracion_lenta'] = cfg['calibration']['hands']
            out['propuesta_en_archivo_s'] = e['proposed']
    return out


if __name__=='__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('archivo',type=Path)
    torch.set_num_threads(1)
    print(json.dumps(read(parser.parse_args().archivo),allow_nan=False,indent=2,ensure_ascii=False))

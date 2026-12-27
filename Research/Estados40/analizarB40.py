"""Lector experimental de una grabación local. Los resultados no orientan decisiones clínicas."""
import argparse
import json
from pathlib import Path
import cv2
import torch
from inferir37 import initial_frame
from observar38 import decode
from analizar40 import describe
from extraer40 import stream
from inferir40 import observation
from politicaB40 import config,timeline_b,LABELS,UNKNOWN,DONE


def inspect(t,im,precise,rest,cfg=None):
    pairs = ((observation(row,x,rest),row) for row,x in stream(t,im,precise,rest))
    history = []
    for v in timeline_b(pairs,cfg or config()):
        history.append(v)
        if v['event']:
            break
    return history


def read(path):
    base = dict(experimental=True,estado=LABELS[UNKNOWN],modo='40B',
                aviso='Ensayo en simulaciones. Sin validación clínica. No indica cuándo dejar de grabar.')
    if not Path(path).is_file():
        return dict(base,motivo='archivo inexistente')
    cfg = config()
    try:
        visits = inspect(*decode(path),initial_frame(path),cfg)
    except (ValueError,cv2.error):
        return dict(base,motivo='video o marcas temporales no válidas')
    if not visits:
        return dict(base,motivo='sin una visita evaluable desde el segundo 7')
    result = visits[-1]
    base.update(estado=LABELS[result['state']],motivo=result['reason'],observado_hasta_s=result['at'],
                historia=[dict(instante_s=x['at'],estado=LABELS[x['state']],motivo=x['reason']) for x in visits])
    out = result['event']
    if out:
        assert result['state']==DONE
        t,w = out['t90'],out['interval']
        base.update(t90_s=t,retirada_s=out['onset'],cruce_en_archivo_s=out['instant'],
                    confirmacion_en_archivo_s=out['at'],espera_estimada_s=out['at']-out['instant'],
                    contacto_xy_90x160=out['contact'],banda_descriptiva_s=[max(0.,t-w),t+w])
    return base


if __name__=='__main__':
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('archivo',type=Path)
    cli.add_argument('--texto',action='store_true')
    args = cli.parse_args()
    torch.set_num_threads(1)
    r = read(args.archivo)
    print(describe(r) if args.texto else json.dumps(r,allow_nan=False,indent=2,ensure_ascii=False))

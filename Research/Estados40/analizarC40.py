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
from politica40 import LABELS,UNKNOWN,DONE,STALLED,ACTIVE,EMPTY,same
from politicaB40 import diagnose
from politicaC40 import config,admit
from contraste40 import proposals


def inspect(t,im,precise,rest,cfg=None):
    cfg = cfg or config()
    history,visits,prev = [],[],None
    for row,grid in stream(t,im,precise,rest):
        history.append(row)
        x = observation(row,grid,rest)
        m = x['m']
        linked = prev is not None and 'net' in x and same(dict(prev['m'],radius=prev['m']['radius_px']),
                                                          dict(m,radius=m['radius_px']))
        state = diagnose(x,prev) if linked else UNKNOWN
        event = None
        if 'net' in x:
            for raw,branch in proposals(history):
                if raw is row:
                    event = admit(row,branch,x)
            prev = x
        if event:
            state = DONE
            event['interval'] = event['spread']*cfg['factor']
        reason = (event['branch'] if event else 'incertidumbre del cruce' if state==DONE
                  else 'sin continuidad anatómica' if not linked else LABELS[state])
        visits.append(dict(at=m['tick'],state=state,reason=reason,event=event,observed=linked))
        if event:
            break
    return visits


def read(path):
    base = dict(experimental=True,estado=LABELS[UNKNOWN],modo='40C',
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

"""Lectura local de una sola grabación. Requiere los pesos congelados del laboratorio."""
import argparse
import json
from pathlib import Path
import cv2
import torch
from inferir37 import initial_frame
from observar38 import decode
from analizar40 import describe as summary
from extraer40 import stream
from inferir40 import observation
from red41 import infer
from registros41 import link,add_profiles
from politica41 import config,visit,LABELS,UNKNOWN,DONE


def inspect(t,im,precise,rest,cfg=None):
    cfg = cfg or config()
    history,old,colors,visits = [],[],[],[]
    prev = None
    for row,grid in stream(t,im,precise,rest):
        history.append(row)
        old.append(observation(row,grid,rest))
        if grid is not None:
            colors.extend(infer(grid[None]))
        x = link(history,old,colors)[-1]
        if grid is not None:
            add_profiles([x],[grid])
        result = visit(x,prev,cfg)
        visits.append(result)
        if result['event']:
            break
        if 'net' in x:
            prev = x
    return visits


def optical(x):
    c = x['color']
    if c is None:
        return None
    return dict(instante_s=x['at'],indice='ln(G/R)',observado=c['observed'],recuperado=c['limit'],
                banda_descriptiva=[c['limit']-c['radius'],c['limit']+c['radius']])


def read(path):
    base = dict(experimental=True,estado=LABELS[UNKNOWN],modo='41',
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
                historia=[dict(instante_s=x['at'],estado=LABELS[x['state']],motivo=x['reason'],
                               color=optical(x)) for x in visits])
    out = result['event']
    if out:
        assert result['state']==DONE
        t,w = out['t90'],out['interval']
        base.update(t90_s=t,retirada_s=out['onset'],cruce_en_archivo_s=out['instant'],
                    confirmacion_en_archivo_s=out['at'],espera_estimada_s=out['at']-out['instant'],
                    contacto_xy_90x160=out['contact'],banda_descriptiva_s=[max(0.,t-w),t+w],
                    color=optical(result))
    return base


def describe(result):
    lines = [summary(result)]
    if result.get('color'):
        c = result['color']
        lo,hi = c['banda_descriptiva']
        lines.extend([f"Color observado {c['observado']:.4f} · Recuperado estimado {c['recuperado']:.4f} en ln(G/R)",
                      f"Banda de color de {lo:.4f} a {hi:.4f} · Calibrada en visitas simuladas",
                      "Las bandas son descriptivas. El índice de color no cuantifica el flujo sanguíneo."])
    return '\n'.join(lines)


if __name__=='__main__':
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('archivo',type=Path)
    cli.add_argument('--texto',action='store_true')
    args = cli.parse_args()
    torch.set_num_threads(1)
    r = read(args.archivo)
    print(describe(r) if args.texto else json.dumps(r,allow_nan=False,indent=2,ensure_ascii=False))

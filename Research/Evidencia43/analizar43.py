"""Capilar 43 · Lectura experimental de un video local, sin registro ni transmisión."""
import argparse
import json
from pathlib import Path
import cv2
import torch
from analizar41 import (describe,optical,decode,initial_frame,stream,observation,infer,link,
                        add_profiles,LABELS,UNKNOWN,DONE)
from politica43 import timeline,config
from entradas43 import add
from mapas43 import map_grid
from incremento43 import increments


def observations(t,im,precise,rest):
    history,old,colors = [],[],[]
    for row,grid in stream(t,im,precise,rest):
        history.append(row)
        old.append(observation(row,grid,rest))
        if grid is not None:
            colors.extend(infer(grid[None]))
        x = link(history,old,colors)[-1]
        if grid is not None:
            add_profiles([x],[grid])
            add(x,grid,map_grid([x],grid[None])[0])
            x['inc'] = increments(grid[None])[0]
        yield x


def inspect(t,im,precise,rest,cfg=None):
    return list(timeline(observations(t,im,precise,rest),cfg or config()))


def read(path):
    base = dict(experimental=True,estado=LABELS[UNKNOWN],modo='43',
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
                    color=optical(result),via=out['branch'],evidencia=out['motion'])
    return base


if __name__=='__main__':
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('archivo',type=Path)
    cli.add_argument('--texto',action='store_true')
    args = cli.parse_args()
    torch.set_num_threads(1)
    r = read(args.archivo)
    print(describe(r) if args.texto else json.dumps(r,allow_nan=False,indent=2,ensure_ascii=False))

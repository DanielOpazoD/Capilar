"""Análisis local de un MP4. No requiere manifiestos, anotaciones ni otro video."""
import argparse
import json
from pathlib import Path

import cv2 as cv
import numpy as np
import torch

from extraer33 import extract
from decidir34 import direct as previous,load as policy34
from red34 import infer as network34
from rejilla34 import grid as grid34
from campos35 import AXIS,grid
from cruce35 import agreement
from predecir35 import observed
from optica35 import encode
from red35 import infer as network35,BRANCHES
from decidir35 import load,predict,CLOCKS


def protect(out):
    """Capa de presentación posterior a la prueba, sin cambiar el motor congelado."""
    if 't90_s' in out and out['ultimo_dato_s']<float(AXIS[-1]):
        return dict(estado='sin cifra',experimental=True,ultimo_dato_s=out['ultimo_dato_s'],
                    ventana_requerida_s=float(AXIS[-1]),
                    motivo='Final incierto. Falta seguimiento hasta 21,25 s tras la retirada en el lector experimental.')
    return out


def read(path,details=False,*,full_window=True,tint_filter=False):
    path=Path(path)
    def stop(reason):
        return dict(estado='sin cifra',motivo=str(reason),experimental=True),None
    if not path.is_file():
        return stop('Archivo inexistente')
    p=load()
    try:
        o=extract(path)
        if o['reason']:
            return stop(o['reason'])
        before,_,_=previous(path,o,policy34())
        if not before['admit'][0] or before['value'][0]>o['t'][-1]:
            return stop('Sin admisión de 34')
        stable=network34(grid34(o)[None],'estable')[:,:,0].mean(1)
        x=grid(o)[None]
        z,d,stats=observed(x)
        q=dict(base=before['value'],admit=before['admit'],stable=stable,radius=before['radius'],luz=stats)
        curves={}
        for b,mode in BRANCHES.items():
            a=z if mode=='tejido' else encode(x,'color')
            q[b],vals=network35(a,d['seen'],b,curves=True)
            if details:
                curves[b]=vals[0].tolist()
        new=predict(q,p)
    except (ValueError,cv.error) as e:
        return stop(e)
    if not new['support'][0]:
        return stop('No hay seguimiento hasta el final estimado')
    if new['glare'][0]:
        return stop('Reflejo sin evidencia suficiente de recuperación')
    if not new['admit'][0]:
        return stop('Señal insuficiente')
    value=float(new['value'][0])
    width=float(new['radius'][0])
    start=float(o['onset'])
    out=dict(estado='estimación experimental',experimental=True,retirada_s=start,t90_s=value,
             fin_s=start+value,intervalo_simulado_s=[max(0.,value-width),value+width],
             aviso='Investigación con datos simulados. Sin validación clínica.')
    # Aviso descriptivo. La presencia de soporte no demuestra una meseta.
    out['ultimo_dato_s']=float(stats[0,8])
    out['intervalo_excede_seguimiento']=value+width>out['ultimo_dato_s']
    if out['intervalo_excede_seguimiento']:
        out['aviso']+=' La grabación no cubre todo el intervalo. El final puede estar incompleto.'
    if full_window:
        out=protect(out)
        if 't90_s' not in out:
            return out,None
    if tint_filter:
        from tinte35 import reject
        blocked,_=reject(x,stats)
        if blocked[0]:
            return stop('Reflejo de color según el filtro experimental')
        out['filtro_tinte']=True
    detail=None
    if details:
        detail=dict(t_desde_retirada_s=AXIS.tolist(),
                    contraste=agreement({k:v[0] for k,v in d.items()},curves,value),
                    relojes_s={k:float(v) for k,v in zip(CLOCKS,new['y'][0],strict=True)},
                    optical={k:v[0].tolist() for k,v in d.items()},deficit_estimado=curves,
                    nota='Las señales ópticas son relativas. Solo interpretar muestras visibles con seen igual a 1.')
    return out,detail


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('video',type=Path)
    parser.add_argument('--filtro-tinte',action='store_true',
                        help='Añadir el veto secundario de reflejos de color')
    parser.add_argument('--traza',type=Path,help='Crear un JSON nuevo con la luz, el tejido y los relojes')
    args=parser.parse_args()
    torch.set_num_threads(2)
    result,details=read(args.video,args.traza is not None,tint_filter=args.filtro_tinte)
    if details and args.traza:
        try:
            with args.traza.open('x') as f:
                json.dump(details,f,ensure_ascii=False,allow_nan=False)
        except OSError as exc:
            parser.error(str(exc))
    print(json.dumps(result,indent=2,ensure_ascii=False,allow_nan=False))

"""Capilar 36. Lector experimental local de una grabación sin duración requerida de 21,25 s."""
import argparse
import json
from pathlib import Path
import numpy as np
import torch
from observar36 import single
from inferir36 import score
from politica36 import load,decision,strict


def read(path,*,confirm=False):
    policy=load()
    meta,x=single(path)
    if x is None:
        return dict(estado='sin cifra',motivo=meta['reason'],experimental=True),None
    q={k:float(a[0]) for k,a in score(x[None]).items()}
    out=decision(q,policy)
    enough=strict(q,out)
    trace=dict(diagnostico=q,motivo=out['status'],estabilizacion_doble=enough,
               dispersion_s=out['uncertainty'],fuerza=out['strength'])
    result=dict(estado='sin cifra',experimental=True,retirada_s=meta['onset'],
                seguimiento_s=q['end'],modo='doble confirmación' if confirm else 'principal',
                aviso='Resultado de investigación sin validación clínica.')
    if 'final' not in out:
        result['motivo']=out['status']
    elif confirm and not enough:
        result['motivo']='falta confirmación del final o seguimiento del intervalo'
    else:
        t=out['final']
        radius=out['radius']
        result.update(estado='estimación experimental',t90_s=t,fin_s=meta['onset']+t,
                      intervalo_simulado_s=[max(0.,t-radius),t+radius],
                      doble_confirmacion=enough)
        if not enough:
            result['aviso']+=' La estabilización o el intervalo aún tienen soporte insuficiente.'
    return result,trace


if __name__=='__main__':
    args=argparse.ArgumentParser(description=__doc__)
    args.add_argument('video',type=Path)
    args.add_argument('--confirmar-meseta',action='store_true',
                      help='Exigir dos indicios de estabilización y margen para el intervalo.')
    args.add_argument('--traza',type=Path,help='Crear un JSON de diagnóstico sin sobrescribir archivos.')
    opt=args.parse_args()
    torch.set_num_threads(2)
    r,info=read(opt.video,confirm=opt.confirmar_meseta)
    if info and opt.traza:
        try:
            with opt.traza.open('x') as f:
                json.dump(info,f,ensure_ascii=False,allow_nan=False,indent=2)
        except OSError as exc:
            args.error(str(exc))
    print(json.dumps(r,ensure_ascii=False,allow_nan=False,indent=2))

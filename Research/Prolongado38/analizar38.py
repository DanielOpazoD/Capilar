"""Lectura de laboratorio de un solo archivo, sin verdad del simulador."""
import argparse
import json
from pathlib import Path
import torch

from observar38 import single
from inferir37 import initial_frame
from comparador38 import before
from inferir38 import clocks
from politica38 import policy,decision


def read(path,*,confirm=False):
    cfg = policy()
    meta,x = single(path)
    result = dict(experimental=True,estado='sin cifra',modo='confirmación' if confirm else 'comparación',
                  aviso='Resultado experimental sin validación clínica. No indica cuándo detener la grabación.')
    if x is None:
        return dict(result,motivo=meta['reason'])
    baseline,_ = before(x,meta,lambda:initial_frame(path))
    v = clocks(x[None])[0] if 'final' in baseline else {}
    out = decision(baseline,v,cfg,require=confirm)
    if 'final' not in out:
        return dict(result,motivo=out['status'])
    t = out['final']
    result.update(estado='estimación experimental',t90_s=t,retirada_s=meta['onset'],
                  cruce_en_archivo_s=meta['onset']+t,hasta_s=v['end'],
                  confirmado=out['confirmed'],via=out['route'],
                  banda_descriptiva_s=[max(0.,t-out['radius']),t+out['radius']],
                  incertidumbre='Banda ajustada en desarrollo. No garantiza cobertura fuera de ese conjunto.')
    if out['warning']:
        result['precaucion'] = out['warning']
    return result


if __name__=='__main__':
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('archivo',type=Path)
    cli.add_argument('--confirmar',action='store_true',help='Omitir la cifra ante señales de cruce pendiente.')
    opt = cli.parse_args()
    torch.set_num_threads(1)
    print(json.dumps(read(opt.archivo,confirm=opt.confirmar),allow_nan=False,ensure_ascii=False,indent=2))

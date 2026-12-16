"""Analizador local de investigación para videos del pulpejo de hasta 40 s."""
import sys
import json
import argparse
from functools import lru_cache
from pathlib import Path

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]/'build'
sys.path.extend(str(HERE.parent/p) for p in ('Temporal29','Adaptacion28','Densidad27','Temporal26',
                                            'Temporal25','Optica24','Optica23','Curva22'))
sys.path.insert(0,str(ROOT/'r26/py'))

import torch
import numpy as np
from observar30 import observe,pose
from senal30 import usable,features
from predecir30 import single
from compacta30 import infer


@lru_cache(maxsize=2)
def parameters(b):
    return json.loads((b/'modelo30.json').read_text())


def analyze(path,b=ROOT/'r30',mode='principal'):
    if mode not in ('principal','compacta','ambas'):
        raise ValueError('Modo incorrecto')
    out=dict(aviso='Prototipo experimental con entrenamiento sintético, sin validación clínica.',
             t90_s=None,intervalo_s=None,compacta_s=None)
    try:
        o=observe(path,pose(b.parent/'r24'))
    except ValueError as exc:
        return dict(out,motivo='Video incompatible o seguimiento insuficiente',detalle=str(exc))
    if 'onset' in o and np.isfinite(o['onset']):
        out['retirada_s']=float(o['onset'])
    if 't' in o and len(o['t']) and np.isfinite(o['t'][-1]):
        out['seguimiento_s']=float(o['t'][-1])
        if o['t'][-1]<10.:
            return dict(out,motivo='Menos de 10 s tras la retirada')
        out['seguimiento_menor_que_en_simulaciones']=bool(o['t'][-1]<14.5)
    if not usable(o):
        return dict(out,motivo='No se pudo seguir el pulpejo')
    x=features(o)
    if mode!='compacta':
        p=single(b,x, o,parameters(b))
        out.update(t90_s=p['main'],intervalo_s=p['interval'])
    if mode!='principal':
        out['compacta_s']=infer(b,x[None])[0]
    chosen=out['compacta_s'] if mode=='compacta' else out['t90_s']
    return dict(out,motivo='Sin señal suficiente' if chosen is None else 'Estimación experimental')


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('video',type=Path)
    parser.add_argument('destino',type=Path)
    parser.add_argument('--modelos',type=Path,default=ROOT/'r30')
    parser.add_argument('--modo',choices=('principal','compacta','ambas'),default='principal')
    args=parser.parse_args()
    if not args.video.is_file():
        parser.error('Falta el archivo de entrada')
    torch.set_num_threads(2)
    result=analyze(args.video,args.modelos,args.modo)
    with args.destino.open('x') as f:
        print(json.dumps(result,ensure_ascii=False,allow_nan=False,indent=2),file=f)

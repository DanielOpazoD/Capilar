"""Lector experimental. El archivo de salida debe ser nuevo."""
import argparse
import json
from pathlib import Path
import sys

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'Ritmo30'))
from analizar30 import ROOT,observe,pose,usable,features
import torch
import numpy as np
from predecir31 import single


def analyze(path,b=ROOT/'r30',d=ROOT/'r31'):
    out=dict(aviso='Investigación con datos sintéticos, sin validación clínica.',
             t90_s=None,intervalo_s=None,referencia30_s=None)
    try:
        o=observe(path,pose(b.parent/'r24'))
    except ValueError as exc:
        return dict(out,motivo='Reloj o seguimiento insuficiente',detalle=str(exc))
    if 'onset' in o and np.isfinite(o['onset']):
        out['retirada_s']=float(o['onset'])
    if 't' in o and len(o['t']) and np.isfinite(o['t'][-1]):
        out['seguimiento_s']=float(o['t'][-1])
        if out['seguimiento_s']<10.:
            return dict(out,motivo='Menos de 10 s tras la retirada')
        out['seguimiento_menor_que_en_simulaciones']=bool(o['t'][-1]<14.5)
    if not usable(o):
        return dict(out,motivo='No se pudo seguir el pulpejo')
    r=single(b,d,features(o))
    if r is None:
        return dict(out,motivo='Sin señal suficiente según el detector de 30')
    return dict(out,**r,motivo='Estimación experimental')


if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('video',type=Path)
    cli.add_argument('destino',type=Path)
    cli.add_argument('--modelos',type=Path,default=ROOT/'r31')
    args=cli.parse_args()
    if not args.video.is_file():
        cli.error('Falta el video de entrada')
    torch.set_num_threads(2)
    data=analyze(args.video,ROOT/'r30',args.modelos)
    with args.destino.open('x') as f:
        print(json.dumps(data,indent=2,ensure_ascii=False,allow_nan=False),file=f)

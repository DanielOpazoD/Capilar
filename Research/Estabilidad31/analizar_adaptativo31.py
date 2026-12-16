"""Modo de investigación para la retirada en los primeros 10 s y seguimiento largo."""
import argparse
from pathlib import Path
import json
import torch
from analizar31 import ROOT
from observar30 import pose
from ventana31 import observe_windows
from adaptar31 import predict


def analyze(path,b=ROOT/'r30',d=ROOT/'r31'):
    out=dict(aviso='Investigación sintética. Sin validación clínica. Retirada prevista en los primeros 10 s.')
    try:
        raw=observe_windows(path,pose(b.parent/'r24'))
    except ValueError as exc:
        return dict(out,t90_s=None,motivo='Video incompatible',detalle=str(exc))
    return dict(out,**predict(b,d,raw))


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('video',type=Path)
    parser.add_argument('destino',type=Path)
    parser.add_argument('--modelos',type=Path,default=ROOT/'r31')
    args=parser.parse_args()
    if not args.video.is_file():
        parser.error('Falta el video')
    torch.set_num_threads(2)
    result=analyze(args.video,ROOT/'r30',args.modelos)
    with args.destino.open('x') as f:
        print(json.dumps(result,indent=2,allow_nan=False,ensure_ascii=False),file=f)

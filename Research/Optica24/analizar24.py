"""Procesar un vídeo con los modelos locales de la ronda 24, fuera de la app."""
from pathlib import Path
import argparse
import json
import sys
import joblib
import numpy as np
here = Path(__file__).resolve().parent
sys.path.extend([str(here.parent/'Optica23'),str(here.parent/'Curva22')])
import lector24
from muestreo24 import fields


def analyze(root,video):
    # Los modelos joblib solo deben proceder del entrenamiento local.
    lector24.init(root)
    obs = fields(video,joblib.load(root/'pose.joblib'))
    if "tip" in obs:
        obs["tip"] = np.asarray(obs["tip"])
    result = lector24.read(obs,lector24.MODEL,lector24.ANGULAR,lector24.GATE,True,True)
    out = dict(aviso='Estimaciones experimentales de simulación. Sin validación clínica.',
               selector_s=result.get('value'),compensacion_continua_s=result.get('adapted'),
               detalle_selector=result)
    return out


if __name__=='__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('video',type=Path)
    parser.add_argument('output',type=Path)
    parser.add_argument('--modelos',type=Path,default=here.parents[1]/'build'/'r24')
    args = parser.parse_args()
    report = analyze(args.modelos,args.video)
    with args.output.open('x') as f:
        print(json.dumps(report,indent=2,ensure_ascii=False,allow_nan=False),file=f)

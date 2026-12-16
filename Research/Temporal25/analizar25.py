"""Evaluar una grabación local con el criterio conservador de investigación."""
import argparse
import json
from pathlib import Path
import sys
import joblib
import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.extend(str(HERE.parent/p) for p in ('Optica24','Optica23','Curva22'))
import observar25
import lector24
from protegido25 import protected
from leer25 import infer


def analyze(video,root):
    # Los modelos serializados provienen únicamente del entrenamiento local.
    observar25.init(root/'r24')
    obs = observar25.observe(video,observar25.POSE)
    old = lector24.read(obs,lector24.MODEL,lector24.ANGULAR,lector24.GATE,True)
    obs.update(baseline=old.get('adapted') or np.nan,vote=old.get('vote',0.))
    sensor = joblib.load(root/'r25/senal.joblib')
    models = joblib.load(root/'r25/temporal.joblib')
    value = protected(obs,sensor,models)
    output = dict(aviso='Investigación sintética. Sin validación clínica.',lector24_s=old.get('adapted'),
                  inicio_estimado_s=float(obs['onset']) if 'onset' in obs else None,
                  temporal_s=value.get('value'),motivo=value['reason'])
    if 'value' in value:
        output['trayectorias'] = infer(obs,sensor,detail=True)['curves']
    return output


if __name__=='__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('video',type=Path)
    parser.add_argument('output',type=Path)
    parser.add_argument('--modelos',type=Path,default=HERE.parents[1]/'build')
    args = parser.parse_args()
    report = analyze(args.video,args.modelos)
    with args.output.open('x') as f:
        print(json.dumps(report,indent=2,ensure_ascii=False,allow_nan=False),file=f)

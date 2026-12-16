"""Un video local. Estimador de investigación de 27 con admisión congelada de 26C."""
import argparse
import json
from pathlib import Path
import sys

HERE=Path(__file__).resolve().parent
BASE=HERE.parents[1]/'build'
sys.path.extend(str(HERE.parent/k) for k in ('Temporal26','Temporal25','Optica24','Optica23','Curva22'))
if (BASE/'r26/py').is_dir():
    sys.path.insert(0,str(BASE/'r26/py'))

import numpy as np
import torch
import joblib
from analizar26 import read_video
import protegido25
from campo26 import observations,valid
from lector26 import gate_features,combine,bundle,infer
from confirmar26 import decide
from contraste26 import amplitude
from evidencia26 import scores,rescue,features
from espectral26 import spectral
from combinar27 import decision,bounds
from entrenar27 import models,predict
from optica27 import decompose,encode
from perfil27 import cross_reference


def reference(obs,base,w,x):
    protegido25.init(base/'r25')
    previous=protegido25.protected(obs,protegido25.SENSOR,protegido25.MODELS)
    first,votes,curves=infer(x,bundle(w))
    second=infer(x,bundle(w/'duracion'))[0][0]
    p=combine(first[0],previous.get('value'))
    b=decide(p,second)
    if not amplitude(obs):
        return None
    classifier,limit=joblib.load(w/'cromatico.joblib')
    color=float(scores(classifier,features(spectral(obs)[None]))[0])
    gate,cut=joblib.load(w/'contraste.joblib')
    feat=gate_features(obs,votes[:,0],curves[0])
    value=float(gate.predict_proba([feat])[0,1]) if feat is not None else 0.
    return rescue(p,b,second,value,cut,color,limit)


def analyze(path,base=BASE,z=None,veto=False):
    z=z or base/'r27'
    w=base/'r26'
    output=dict(aviso='Investigación con entrenamiento sintético, sin validación clínica.',
                tiempo26C_s=None,tiempo27_s=None,intervalo27_s=None)
    if veto:
        output.update(tiempo27B_s=None)
    try:
        obs,why=read_video(path,base)
    except ValueError as exc:
        return dict(output,motivo='No se pudo reconstruir la retirada o el seguimiento',detalle=str(exc))
    if 'onset' in obs:
        output['retirada_estimada_s']=float(obs['onset'])
    if 't' in obs and len(obs['t']):
        output['seguimiento_hasta_s']=float(obs['t'][-1])
        if obs['t'][-1]<10.:
            return dict(output,motivo='Menos de 10 s de seguimiento tras la retirada')
    if not valid(obs):
        return dict(output,motivo='Seguimiento insuficiente',detalle=why)
    data=observations(obs)[None]
    if not np.isfinite(data).all():
        return dict(output,motivo='Registro incompleto')
    earlier=reference(obs,base,w,data)
    if earlier is None:
        return dict(output,motivo='Sin evidencia suficiente según 26C')
    s=decompose(obs)
    checks=cross_reference(obs,s)
    p=dict(dual=earlier)
    for key,series in [('x',encode(s)[None]),('plain',encode(decompose(obs,False))[None]),('prior',data)]:
        values,_=predict(models(z,key),series)
        p[key]=float(values.mean())
        if key=='x':
            p['spread']=float(values.std())
    params=json.loads((z/'mezcla.json').read_text())
    decision(p,params)
    if veto:
        from fuente27 import features as source_features
        from veto27 import allowed,score
        models_light,info=joblib.load(z/'fuente.joblib')
        confidence=float(score(models_light,source_features(s)[None])[0])
        value=allowed(p['combined'],confidence,info['cuts']['cauto'])
        output.update(tiempo27B_s=value,indice27B=confidence,
                      motivo27B='Compatible con luz local, se omite el tiempo' if value is None
                      else 'Estimación experimental conservada')
    return dict(output,motivo='Estimación experimental',tiempo26C_s=earlier,
                tiempo27_s=p['combined'],intervalo27_s=bounds(p,params),
                variacion_log_testigo=dict(antes=checks[0],ganancia=checks[1],fuera_de_muestra=checks[2]))


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('video',type=Path)
    parser.add_argument('destino',type=Path)
    parser.add_argument('--modelos',type=Path,default=BASE)
    parser.add_argument('--pesos27',type=Path)
    parser.add_argument('--veto',action='store_true',help='Comparar también con la abstención experimental 27B')
    args=parser.parse_args()
    if not args.video.is_file():
        parser.error('Archivo inexistente')
    torch.set_num_threads(3)
    result=analyze(args.video,args.modelos,args.pesos27,args.veto)
    with args.destino.open('x') as f:
        print(json.dumps(result,indent=2,ensure_ascii=False,allow_nan=False),file=f)

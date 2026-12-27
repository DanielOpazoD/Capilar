"""Análisis local experimental de una grabación, sin etiquetas del simulador."""
import argparse
import json
import sys
from pathlib import Path

HERE=Path(__file__).resolve().parent
BASE=HERE.parents[1]/'build'
sys.path.extend(str(HERE.parent/d) for d in ('Densidad27','Temporal26','Temporal25','Optica24','Optica23','Curva22'))
if (BASE/'r26/py').is_dir():
    sys.path.insert(0,str(BASE/'r26/py'))

import joblib
import numpy as np
import torch
from analizar26 import read_video,NOTICE
from analizar27 import reference
from campo26 import valid,observations
from combinar27 import decision
from entrenar27 import models,predict
from optica27 import decompose,encode
import fuente27,veto27,veto28,contexto28,transitorios28,limpiar28
from detector28 import light_score
from expertos28 import bundle
from iluminacion28 import pair
from relojes28 import clocks
from transferir28 import features
from selector28 import score,bounds


def infer(o,data,prior,z,h):
    p=dict(dual=prior)
    s=decompose(o)
    series={'x':encode(s)[None],'plain':encode(decompose(o,False))[None],'prior':data}
    for key,x in series.items():
        values=predict(models(z,key),x)[0]
        p[key]=float(values.mean())
        if key=='x':
            p['spread']=float(values.std())
    decision(p,json.loads((z/'mezcla.json').read_text()))
    for view,name,spread in [('plain','pulp','sdP'),('x','joint','sdS')]:
        values=predict(bundle(h,view),series[view])[0]
        p.update({name:float(values.mean()),spread:float(values.std())})
    x=features(o)[None]
    rgb=fuente27.features(s)[None]
    p['clock']=float(light_score(joblib.load(h/'reloj.joblib'),x)[0])
    regions=pair(o)[None]
    row=dict(p=p,optics=x[0],light=clocks(h,regions)[0])
    params=json.loads((h/'modelo.json').read_text())
    score(joblib.load(h/'selector.joblib'),params,[row])
    earlier,threshold=joblib.load(z/'fuente.joblib')
    models28,info=joblib.load(h/'veto.joblib')
    veto28.apply(p,veto27.score(earlier,rgb)[0],veto28.support(models28,x,rgb)[0],threshold,info)
    focus=veto28.support(joblib.load(h/'contexto.joblib'),x,rgb)
    contexto28.apply(p,focus[0],x[0])
    pulse=transitorios28.scores(joblib.load(h/'pulso.joblib'),transitorios28.descriptor(regions))[0]
    transitorios28.adjust(p,pulse)
    lo,hi=limpiar28.infer(h,z,[a[None] for a in limpiar28.views(o)])
    limpiar28.adjust(p,lo[0],hi[0])
    return p


def analyze(path,base=BASE,h=None):
    h=h or base/'r28'
    out=dict(aviso=NOTICE,tiempo27_s=None,tiempo28_s=None,tiempo28B_s=None,tiempo28C_s=None,tiempo28D_s=None,
             tiempo28D_con_veto_s=None,tiempo28D_estricto_s=None,tiempo28D_doble_veto_s=None,
             intervalo28_s=None,intervalo28B_s=None,tiempo28B_con_veto_s=None,tiempo28B_estricto_s=None,tiempo28B_doble_veto_s=None)
    try:
        obs,why=read_video(path,base)
    except ValueError as exc:
        return dict(out,motivo='No se pudo leer el video o reconstruir la retirada',detalle=str(exc))
    if 'onset' in obs:
        out['retirada_estimada_s']=float(obs['onset'])
    if 't' in obs and len(obs['t']):
        out['seguimiento_hasta_s']=float(obs['t'][-1])
        if obs['t'][-1]<10.:
            return dict(out,motivo='Menos de 10 s de seguimiento tras la retirada')
    if not valid(obs):
        return dict(out,motivo='Seguimiento insuficiente',detalle=why)
    if any(not np.isfinite(obs[k]).all() for k in ('aligned','shaft','xy','tip')):
        return dict(out,motivo='Color o trayectoria incompletos')
    data=observations(obs)[None]
    if not np.isfinite(data).all():
        return dict(out,motivo='Registro incompleto')
    earlier=reference(obs,base,base/'r26',data)
    if earlier is None:
        return dict(out,motivo='Sin evidencia suficiente según 26C')
    p=infer(obs,data,earlier,base/'r27',h)
    return dict(out,motivo='Lectura experimental',tiempo27_s=p['combined'],
                tiempo28_s=p['adapted'],tiempo28B_s=p['context'],
                tiempo28C_s=p['transient'],tiempo28D_s=p['clean'],tiempo28D_con_veto_s=p.get('guardD'),
                tiempo28D_estricto_s=p.get('strictD'),tiempo28D_doble_veto_s=p.get('doubleD'),
                indice_de_destello=p['flash'],coincidencia_con_destellos=p['sharedC'],
                pesos28D=dict(lector27=p['baseWeight'],pulpejo=p['localWeight']-p['shaftC'],asistido=p['shaftC']),
                intervalo28_s=bounds(p,json.loads((h/'modelo.json').read_text())),
                intervalo28B_s=contexto28.bounds(p,json.loads((h/'modeloB.json').read_text())),
                tiempo28B_con_veto_s=p.get('guardB'),tiempo28B_estricto_s=p.get('strictB'),
                tiempo28B_doble_veto_s=p.get('doubleB'),
                indice_de_foco=p['focus'],indice_de_coincidencia=p['shared'],referencia_recortada=p['clipped'],
                pesos28B=dict(lector27=p['baseWeight'],pulpejo=p['pulpWeight'],asistido=p['shaftWeight']),
                peso_asistido28=p['weight'],advertencia_de_luz='doubleB' not in p or 'strictB' not in p)


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('video',type=Path)
    parser.add_argument('destino',type=Path)
    parser.add_argument('--modelos',type=Path,default=BASE)
    parser.add_argument('--pesos28',type=Path)
    args=parser.parse_args()
    if not args.video.is_file():
        parser.error('El archivo indicado no existe')
    torch.set_num_threads(3)
    out=analyze(args.video,args.modelos,args.pesos28)
    data=json.dumps(out,indent=2,ensure_ascii=False,allow_nan=False)
    with args.destino.open('x') as f:
        print(data,file=f)

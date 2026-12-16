"""Probar los lectores de investigación sobre una grabación local."""
import argparse
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
BASE = HERE.parents[1]/'build'
sys.path.extend(str(HERE.parent/p) for p in ('Temporal25','Optica24','Optica23','Curva22'))
if (BASE/'r26/py').is_dir():
    sys.path.insert(0,str(BASE/'r26/py'))

import joblib
import numpy as np
import torch
import observar25
import lector24
import protegido25
from campo26 import valid,observations
from red26 import TIMES
from lector26 import bundle,infer,combine,gate_features
from confirmar26 import decide
from resultados26 import bounds
from espectral26 import spectral
from evidencia26 import features,scores,rescue
from contraste26 import amplitude
from respuesta26 import estimate
from tonos26 import merge
from auditoria26 import guard,convert

NOTICE = 'Investigación con entrenamiento sintético, sin validación clínica.'


def read_video(video,root):
    observar25.init(root/'r24')
    obs = observar25.observe(video,observar25.POSE)
    prev = lector24.read(obs,lector24.MODEL,lector24.ANGULAR,lector24.GATE,True)
    obs.update(baseline=prev.get('adapted') or np.nan,vote=prev.get('vote',0.))
    return obs,prev.get('reason')


def analyze(video,root=BASE,weights=None):
    w = weights or root/'r26'
    out = dict(aviso=NOTICE,tiempo26A_s=None,tiempo26B_s=None,tiempo26C_s=None,tiempo26E_s=None)
    try:
        obs,why = read_video(video,root)
    except ValueError as exc:
        return dict(out,motivo='No se pudo reconstruir el reloj o la trayectoria',detalle=str(exc))
    if 'onset' in obs:
        out['inicio_retirada_s'] = float(obs['onset'])
    if 't' in obs and len(obs['t']):
        out['ultimo_instante_seguido_s'] = float(obs['t'][-1])
        if obs['t'][-1]<10:
            return dict(out,motivo='Menos de 10 s de seguimiento tras la retirada')
    if not valid(obs):
        return dict(out,motivo='Sin seguimiento continuo suficiente',detalle=why)
    protegido25.init(root/'r25')
    old = protegido25.protected(obs,protegido25.SENSOR,protegido25.MODELS)
    if 'value' not in old:
        out.update(motivo25=old['reason'],detalle25=why)
    x = observations(obs)[None,:,:]
    if not np.all(np.isfinite(x)):
        return dict(out,motivo='Señal incompleta')
    models = bundle(w)
    conditioned = bundle(w/'duracion')
    first,votes,curves = infer(x,models)
    initial = first[0]
    a = combine(initial,old.get('value'))
    # E combina las lecturas corregida y original también cuando falla el primer
    # detector. Los tiempos de investigación anteriores quedan diferenciados.
    c = infer(x,conditioned)[0][0]
    b = decide(a,c)
    if 'value' in old:
        calibration = json.loads((w/'intervalos.json').read_text())
        out.update(motivo26B=b['reason'],tiempo25_s=old['value'],tiempo26A_s=a['value'],
                   intervalo26A_s=bounds(a,calibration['A']['factor']))
        if 'candidate' in b:
            window = bounds(dict(value=b['candidate'],scale=b['risk']),calibration['B']['factor'])
            out.update(tiempo26B_s=b['candidate'],intervalo26B_s=window,
                       eje_s=TIMES.tolist(),deficit_relativo_modelado=[v[1] for v in c['curve']])
            a.update(b)
    classifier,limit = joblib.load(w/'cromatico.joblib')
    a['chromatic'] = float(scores(classifier,features(spectral(obs)[None]))[0])
    gate,cut = joblib.load(w/'contraste.joblib')
    feat = gate_features(obs,votes[:,0],curves[0])
    score = float(gate.predict_proba([feat])[0,1]) if feat is not None else 0.
    if amplitude(obs):
        out['tiempo26C_s'] = rescue(a,b,c,score,cut,a['chromatic'],limit)
    out['rescate26C'] = 'candidate' not in b and out['tiempo26C_s'] is not None
    if a['chromatic']<=limit:
        return dict(out,motivo26E='Evidencia cromática insuficiente')
    corrected,z = estimate(obs)
    if z is not None:
        f=infer(z[None],models)[0][0]
        g=infer(z[None],conditioned)[0][0]
        alt=decide(combine(f,corrected['old']),g)
        a['tone']=merge(a,g['net'],f['net'],alt.get('candidate'),limit)
    else:
        a['tone']=a.get('candidate')
    result=guard(a,limit)
    if result:
        cal=json.loads((w/'intervaloE.json').read_text())
        return dict(out,motivo26E='cifra',tiempo26E_s=result['safe'],
                    intervalo26E_s=bounds(convert(result),cal['factor']))
    return dict(out,motivo26E='Sin lectura concordante')


if __name__=='__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('video',type=Path)
    p.add_argument('destino',type=Path)
    p.add_argument('--modelos',type=Path,default=BASE)
    p.add_argument('--pesos26',type=Path)
    args = p.parse_args()
    if not args.video.is_file():
        p.error('Vídeo inexistente')
    torch.set_num_threads(4)
    result = analyze(args.video,args.modelos,args.pesos26)
    with args.destino.open('x') as f:
        print(json.dumps(result,ensure_ascii=False,allow_nan=False,indent=2),file=f)

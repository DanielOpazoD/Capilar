"""Probar los dos lectores de investigación sobre una grabación local."""
import argparse
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
BASE = HERE.parents[1]/'build'
sys.path.extend(str(HERE.parent/p) for p in ('Temporal25','Optica24','Optica23','Curva22'))
if (BASE/'r26/py').is_dir():
    sys.path.insert(0,str(BASE/'r26/py'))

import numpy as np
import torch
import observar25
import lector24
import protegido25
from campo26 import valid,observations
from red26 import TIMES
from lector26 import bundle,infer,combine
from confirmar26 import decide
from resultados26 import bounds

NOTICE = 'Investigación con entrenamiento sintético, sin validación clínica.'


def read_video(video,root):
    observar25.init(root/'r24')
    obs = observar25.observe(video,observar25.POSE)
    prev = lector24.read(obs,lector24.MODEL,lector24.ANGULAR,lector24.GATE,True)
    obs.update(baseline=prev.get('adapted') or np.nan,vote=prev.get('vote',0.))
    return obs,prev.get('reason')


def analyze(video,root=BASE,weights=None):
    w = weights or root/'r26'
    out = dict(aviso=NOTICE,tiempo26A_s=None,tiempo26B_s=None)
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
        return dict(out,motivo=old['reason'],detalle=why)
    x = observations(obs)[None,:,:]
    if not np.all(np.isfinite(x)):
        return dict(out,motivo='Señal incompleta')
    initial = infer(x,bundle(w))[0][0]
    conditioned = infer(x,bundle(w/'duracion'))[0][0]
    a = combine(initial,old['value'])
    b = decide(a,conditioned)
    calibration = json.loads((w/'intervalos.json').read_text())
    out.update(motivo=b['reason'],tiempo25_s=old['value'],tiempo26A_s=a['value'],
               intervalo26A_s=bounds(a,calibration['A']['factor']))
    if 'candidate' in b:
        window = bounds(dict(value=b['candidate'],scale=b['risk']),calibration['B']['factor'])
        out.update(tiempo26B_s=b['candidate'],intervalo26B_s=window,
                   eje_s=TIMES.tolist(),deficit_relativo_modelado=[v[1] for v in conditioned['curve']])
    return out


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

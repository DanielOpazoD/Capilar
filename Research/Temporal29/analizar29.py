"""Estimador local de T90. Investigación en videos del pulpejo, sin validación clínica."""
import argparse
import json
from pathlib import Path
import sys

HERE=Path(__file__).resolve().parent
BASE=HERE.parents[1]/'build'
sys.path.insert(0,str(HERE.parent/'Adaptacion28'))

import analizar28
import joblib
import torch
import numpy as np
from analizar26 import read_video,NOTICE
from analizar27 import reference
from campo26 import observations,valid
from optica27 import decompose,encode
from leer29 import READERS,estimate,filename,load
from calibrar29 import apply,interval
import cola29


def infer(o,prior,p,g):
    series=dict(x=encode(decompose(o))[None],plain=encode(decompose(o,False))[None],prior=prior)
    values={k:estimate(load(filename(g,k)),series[view],kind)[0] for k,(kind,view,_) in READERS.items()}
    x=cola29.features(series['x'],series['plain'])
    values['curvas']=cola29.score(joblib.load(g/'cola.joblib'),x)[0]
    info=json.loads((g/'modelo29.json').read_text())
    apply(p,values,info)
    return info


def analyze(path,base=BASE,g=None):
    out=dict(aviso=NOTICE,tiempo27_s=None,tiempo28D_s=None,tiempo29_s=None,
             intervalo_experimental_s=None,con_filtro_s=None,estricto_s=None,doble_filtro_s=None)
    try:
        o,why=read_video(path,base)
    except ValueError as exc:
        return dict(out,motivo='No se pudo reconstruir el video',detalle=str(exc))
    if 'onset' in o and np.isfinite(o['onset']):
        out['retirada_estimada_s']=float(o['onset'])
    if 't' in o and len(o['t']) and np.isfinite(o['t'][-1]):
        out['seguidos_s']=float(o['t'][-1])
        if o['t'][-1]<10.:
            return dict(out,motivo='Menos de 10 s de seguimiento tras la retirada')
    if not valid(o):
        return dict(out,motivo='Seguimiento insuficiente',detalle=why)
    if any(k not in o or not np.isfinite(o[k]).all() for k in ('aligned','shaft','xy','tip','background')):
        return dict(out,motivo='Registro incompleto')
    data=observations(o)[None]
    if not np.isfinite(data).all():
        return dict(out,motivo='Información de color incompleta')
    earlier=reference(o,base,base/'r26',data)
    if earlier is None:
        return dict(out,motivo='Sin evidencia suficiente según el criterio de 28D')
    p=analizar28.infer(o,data,earlier,base/'r27',base/'r28')
    info=infer(o,data,p,g or base/'r29')
    return dict(out,motivo='Estimación experimental',tiempo27_s=p['combined'],tiempo28D_s=p['clean'],
                tiempo29_s=p['time29'],intervalo_experimental_s=interval(p,info),
                con_filtro_s=p.get('veto29'),estricto_s=p.get('strict29'),doble_filtro_s=p.get('both29'),
                advertencia_de_luz='both29' not in p or 'strict29' not in p,
                referencia_recortada=p['clipped'],seguimiento_menor_que_en_simulaciones=bool(o['t'][-1]<14.5))


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('video',type=Path)
    parser.add_argument('destino',type=Path)
    parser.add_argument('--modelos',type=Path,default=BASE)
    parser.add_argument('--pesos29',type=Path)
    args=parser.parse_args()
    if not args.video.is_file():
        parser.error('Video inexistente')
    torch.set_num_threads(2)
    data=json.dumps(analyze(args.video,args.modelos,args.pesos29),allow_nan=False,ensure_ascii=False,indent=2)
    with args.destino.open('x') as f:
        print(data,file=f)

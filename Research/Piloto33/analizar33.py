"""Lector E0 experimental de un MP4. Sin manifiesto de simulación ni acceso a otros videos."""
import argparse
import json
from pathlib import Path
import torch
import numpy as np

from extraer33 import extract
from series33 import series,CHANNELS,baseline
from decidir33 import apply,load
from inferir33 import predictions
from reposo33 import rest


def analyze(path,allow_rescue=False,compare_late=False):
    out=dict(t90_s=None,inicio_reloj_s=None,fin_estimado_s=None,intervalo_s=None,
             via=None,aviso='Experimento sintético. No validado para uso clínico.')
    try:
        o=extract(path)
        if o['reason']:
            return dict(out,motivo=o['reason'])
        t0=float(o['onset'])
        out['inicio_reloj_s']=t0
        base=baseline(o['x'][None])
        if not base['keep'][0] and not allow_rescue:
            return dict(out,motivo='Señal insuficiente para el detector inicial')
        info=np.array([[t0,len(o['t']),o['n_raw'],o['t'][-1],o['distance'],o['mass'],o['after'],o['confidence']]])
        raw=np.stack([series(o[k],o) for k in CHANNELS])[None]
        value,extra,radius=apply(**base,info=info,pred=predictions(raw),policy=load())
        if not base['keep'][0]:
            if not extra[0]:
                return dict(out,motivo='Señal insuficiente para el rescate')
            if not rest(path,o):
                return dict(out,motivo='Reposo inicial sin confirmar o color final discordante')
        t=float(value[0])
        width=float(radius[0])
        out.update(t90_s=t,fin_estimado_s=t+t0,via='rescate' if extra[0] else 'común',
                   intervalo_s=[max(0.,t-width),t+width],motivo=None)
        if compare_late:
            from contraste33 import NAME,NEW,ROOT,checksum
            from red33 import ensemble
            q=json.loads((ROOT/'politicaB.json').read_text())
            if q['weights']!=checksum():
                raise ValueError('Los pesos de 33B no corresponden a la política')
            b=float(ensemble(ROOT,NAME,raw,NEW)[0,0])
            w=q['selected']*float(np.clip((t-6.40)/1.60,0.,1.))
            out['comparacion_33B']=dict(t90_s=t+w*(b-t),intervalo_s=None,
                                       nota='Rama exploratoria sin intervalo propio')
        return out
    except ValueError as exc:
        return dict(out,motivo=str(exc))


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('video',type=Path)
    parser.add_argument('--rescate',action='store_true',help='Incluir la rama experimental con comprobación de reposo')
    args=parser.parse_args()
    parser.add_argument('--contraste',action='store_true',help='Adjuntar la comparación exploratoria 33B')
    if not args.video.is_file():
        parser.error('Archivo de entrada inexistente')
    torch.set_num_threads(2)
    print(json.dumps(analyze(args.video,args.rescate,args.contraste),ensure_ascii=False,allow_nan=False,indent=2))

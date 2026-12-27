"""Lector experimental de un archivo, sin etiquetas ni nombres de banco."""
import argparse
import json
from pathlib import Path
import cv2
import numpy as np
import torch
from extraer33 import extract
from contorno34 import recover,ALLOWED
from decidir34 import direct,load
from rejilla34 import grid


def read(path,*,rescue=False,contour=False,attention=False,contrast=False):
    path=Path(path)
    def reject(reason):
        return dict(estado='sin cifra',motivo=str(reason),experimental=True),None
    if not path.is_file():
        return reject('Archivo inexistente')
    policy=load()
    try:
        o=extract(path)
        why=o['reason']
        if why:
            if not (contour and policy['contour'] and why in ALLOWED):
                return reject(why)
            o,reason=recover(path,why)
            if o is None:
                return reject(reason)
        out,w,q=direct(path,o,policy,renewed=bool(why),attention=attention)
    except (ValueError,cv2.error) as e:
        return reject(e)
    if not out['admit'][0] or (out['added'][0] and not (rescue or why)):
        return reject('Admisión insuficiente')
    t=float(out['value'][0])
    onset=float(o['onset'])
    radius=float(out['radius'][0])
    if t>o['t'][-1] or not np.isfinite([radius,onset]).all():
        return reject('Sin seguimiento hasta el final estimado')
    via='contorno' if why else 'señal' if out['added'][0] else 'común'
    result=dict(estado='estimación experimental',experimental=True,via=via,
                retirada_s=onset,t90_s=t,fin_s=onset+t,
                intervalo_simulado_s=[max(0.,t-radius),t+radius])
    if contrast:
        from red34 import infer
        stable=float(infer(grid(o)[None],'estable')[0,:,0].mean())
        result['comparacion']=dict(mapa_s=float(out['mapa'][0]),estable_s=stable,
                                    nota='Relojes experimentales sin intervalo propio.')
    maps=None
    if w is not None:
        g=grid(o)
        maps=dict(t_desde_retirada_s=g[:,-1].tolist(),observada=g[:,-2].astype(bool).tolist(),
                  pesos=w.tolist(),nota='Atención media del brazo mapa. No equivale a segmentación.')
    return result,maps


if __name__=='__main__':
    p=argparse.ArgumentParser(description='Capilar 34 · investigación local, sin validación clínica')
    p.add_argument('video',type=Path)
    p.add_argument('--rescate',action='store_true',help='Probar recuperación experimental por señal')
    p.add_argument('--contorno',action='store_true',help='Probar seguimiento experimental por contorno')
    p.add_argument('--comparar',action='store_true',help='Adjuntar los relojes de mapa y estabilidad')
    p.add_argument('--mapa',type=Path,help='Exportar los pesos espaciales a un JSON nuevo')
    args=p.parse_args()
    torch.set_num_threads(2)
    result,maps=read(args.video,rescue=args.rescate,contour=args.contorno,attention=bool(args.mapa),
                     contrast=args.comparar)
    if args.mapa and maps:
        try:
            with args.mapa.open('x') as f:
                json.dump(maps,f,allow_nan=False)
        except OSError as exc:
            p.error(str(exc))
    print(json.dumps(result,ensure_ascii=False,allow_nan=False,indent=2))

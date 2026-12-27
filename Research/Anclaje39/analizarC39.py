"""Tercera variante del laboratorio, limitada a un solo archivo local."""
import argparse
import json
from pathlib import Path
import cv2
import torch
from observar38 import decode
from politica39 import policy
from politicaC39 import first
from inferir37 import initial_frame
from analizar39 import describe
from analizarB39 import timeline


def inspect(t,im,precise,rest):
    return first(timeline(t,im,precise,rest))


def read(path):
    policy()
    base = dict(experimental=True,estado='sin cifra',modo='39C',
                aviso='Investigación en simulaciones. Sin validación clínica.')
    if not Path(path).is_file():
        return dict(base,motivo='archivo inexistente')
    try:
        out = inspect(*decode(path),initial_frame(path))
    except (ValueError,cv2.error):
        return dict(base,motivo='video o marcas temporales no válidas')
    if not out:
        return dict(base,motivo='no se corroboró el final de la recuperación en el mismo sitio')
    t,w = out['t90'],out['interval']
    return dict(base,estado='estimación experimental',t90_s=t,retirada_s=out['onset'],
                cruce_en_archivo_s=out['instant'],confirmacion_en_archivo_s=out['at'],
                corroboracion=out['branch'],espera_estimada_s=out['at']-out['instant'],
                contacto_xy_90x160=out['contact'],banda_descriptiva_s=[max(0.,t-w),t+w])


if __name__=='__main__':
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('archivo',type=Path)
    cli.add_argument('--texto',action='store_true')
    args = cli.parse_args()
    torch.set_num_threads(1)
    r = read(args.archivo)
    print(describe(r) if args.texto else json.dumps(r,allow_nan=False,indent=2,ensure_ascii=False))

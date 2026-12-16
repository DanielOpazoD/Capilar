"""Lector experimental B de una sola grabación, sin acceso a las etiquetas."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
import cv2
import numpy as np
import torch
from observar38 import decode,observe
from prefijos39 import ROOT,prefixes
from politica39 import policy
from politicaB39 import first
from inferir37 import initial_frame
from medirB39 import reading
from escalasB39 import enrich,plausible
from analizar39 import describe


def verify():
    policy()
    expected = (Path(__file__).parent/'sesgoB39.sha256').read_text().split()[0]
    if sha256((ROOT/'sesgo.json').read_bytes()).hexdigest()!=expected:
        raise ValueError('Corrección distinta de la evaluada')


def timeline(t,im,precise,rest):
    for tick,m,x in prefixes(t,im,precise):
        row = reading(dict(m,tick=tick),x,rest)
        enrich(row,x,rest)
        yield row
        if plausible(row) and tick+1<=39 and t[-1]+1.e-7>=tick+1:
            n = np.searchsorted(t,tick+1+1.e-7,side='right')
            m,x = observe(t[:n],im[:n],precise[:n])
            extra = reading(dict(m,tick=tick+1),x,rest)
            enrich(extra,x,rest)
            yield extra


def inspect(t,im,precise,rest):
    return first(timeline(t,im,precise,rest))


def read(path):
    verify()
    base = dict(experimental=True,estado='sin cifra',modo='39B',
                aviso='Investigación en simulaciones. Sin validación clínica.')
    if not Path(path).is_file():
        return dict(base,motivo='archivo inexistente')
    try:
        out = inspect(*decode(path),initial_frame(path))
    except (ValueError,cv2.error):
        return dict(base,motivo='video o marcas temporales no válidas')
    if not out:
        return dict(base,motivo='no se confirmó el cruce sobre el mismo sitio')
    t,w = out['t90'],out['interval']
    return dict(base,estado='estimación experimental',t90_s=t,retirada_s=out['onset'],
                cruce_en_archivo_s=out['instant'],confirmacion_en_archivo_s=out['at'],
                espera_estimada_s=out['at']-out['instant'],contacto_xy_90x160=out['contact'],
                banda_descriptiva_s=[max(0.,t-w),t+w])


if __name__=='__main__':
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('archivo',type=Path)
    cli.add_argument('--texto',action='store_true')
    args = cli.parse_args()
    torch.set_num_threads(1)
    r = read(args.archivo)
    print(describe(r) if args.texto else json.dumps(r,allow_nan=False,indent=2,ensure_ascii=False))

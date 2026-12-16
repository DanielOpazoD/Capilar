"""Lector de laboratorio con el veto por sitio del contacto de la prueba B."""
import argparse
from pathlib import Path
import json

import torch

from retirada32 import relative_motion
from seguir32 import sample, tracks, timed, BUILD, load
from testigo32 import check


def analyze(path,work=BUILD/'r32'):
    out = dict(aviso='Prototipo entrenado en simulaciones. Sin validación clínica.',
               t90_s=None,fin_estimado_s=None,inicio_reloj_s=None)
    try:
        r = timed([tracks(path,work)],work)[0]
        frames = sample(path)
    except ValueError as exc:
        return dict(out,motivos=[str(exc)])
    q = r['new']
    ref = check(r,frames,load(work/'testigo32.pt'))
    check_motion = relative_motion(frames,load(work/'partes32.pt'))
    out.update(inicio_reloj_s=r['start'],retirada_relativa_s=check_motion['bracket'],
               desacuerdo_inicio=check_motion['start'] is not None and r['start'] is not None
               and abs(check_motion['start']-r['start'])>.10,
               testigo=ref,muestras_anatomicas=len(r['net'].get('time',[])),motivos=list(q['reasons']))
    if 'time' in q and r['start'] is not None:
        out['seguimiento_s'] = q['time'][-1]-r['start']
    if not q['usable']:
        out['motivos'].append('Menos de 10 s tras la retirada' if out.get('seguimiento_s',10)<10
                              else 'Seguimiento insuficiente')
    elif q['t90'] is None:
        out['motivos'].append('Sin señal suficiente para el detector')
    elif ref is None or not ref['ok']:
        out['motivos'].append('El contacto inicial y el sitio seguido no se confirmaron entre sí')
    if not out['motivos'] and r.get('estimate32') is not None:
        out['t90_s'] = r['estimate32']
        out['fin_estimado_s'] = r['start']+r['estimate32']
    return out


if __name__=='__main__':
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('video',type=Path)
    ap.add_argument('destino',type=Path)
    args = ap.parse_args()
    if not args.video.is_file():
        ap.error('Falta el video de entrada')
    torch.set_num_threads(2)
    result = analyze(args.video)
    with args.destino.open('x') as f:
        print(json.dumps(result,ensure_ascii=False,indent=2,allow_nan=False),file=f)

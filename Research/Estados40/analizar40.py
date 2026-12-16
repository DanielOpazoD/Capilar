"""Lector experimental de una grabación local. Los resultados no orientan decisiones clínicas."""
import argparse
import json
from pathlib import Path
import cv2
import torch
from inferir37 import initial_frame
from observar38 import decode
from prefijos39 import prefixes
from inferir36 import score
from escalasB39 import enrich
from inferir40 import observation
from politica40 import policy,timeline,LABELS,UNKNOWN,DONE


def observe_video(t,im,precise,rest):
    for tick,m,x in prefixes(t,im,precise):
        row = dict(meta=dict(m,tick=tick),ref={})
        if x is not None:
            # Independiente del resultado o la aceptación de un lector previo.
            row['q'] = {k:float(v[0]) for k,v in score(x[None,:106]).items()}
            enrich(row,x,rest)
        yield observation(row,x,rest)


def inspect(t,im,precise,rest,cfg=None):
    history = []
    for v in timeline(observe_video(t,im,precise,rest),cfg or policy()):
        history.append(v)
        if v['event']:
            break
    return history


def read(path):
    base = dict(experimental=True,estado=LABELS[UNKNOWN],modo='40',
                aviso='Ensayo en simulaciones. Sin validación clínica. No indica cuándo dejar de grabar.')
    if not Path(path).is_file():
        return dict(base,motivo='archivo inexistente')
    cfg = policy()
    try:
        visits = inspect(*decode(path),initial_frame(path),cfg)
    except (ValueError,cv2.error):
        return dict(base,motivo='video o marcas temporales no válidas')
    if not visits:
        return dict(base,motivo='sin una visita evaluable desde el segundo 7')
    result = visits[-1]
    base.update(estado=LABELS[result['state']],motivo=result['reason'],observado_hasta_s=result['at'],
                historia=[dict(instante_s=x['at'],estado=LABELS[x['state']],motivo=x['reason']) for x in visits])
    out = result['event']
    if out:
        assert result['state']==DONE
        t,w = out['t90'],out['interval']
        base.update(t90_s=t,retirada_s=out['onset'],cruce_en_archivo_s=out['instant'],
                    confirmacion_en_archivo_s=out['at'],espera_estimada_s=out['at']-out['instant'],
                    contacto_xy_90x160=out['contact'],banda_descriptiva_s=[max(0.,t-w),t+w])
    return base


def describe(r):
    lines = [r['aviso']]
    for v in r.get('historia',[]):
        lines.append(f"{v['instante_s']:2} s  {v['estado']}")
    lines.append(f"Estado estimado del pulpejo • {r['estado']}")
    if 't90_s' in r:
        lo,hi = r['banda_descriptiva_s']
        lines += [f"T90 experimental de {r['t90_s']:.2f} s  ·  Banda descriptiva de {lo:.2f} a {hi:.2f} s",
                  f"Retirada en {r['retirada_s']:.2f} s  ·  Cruce en {r['cruce_en_archivo_s']:.2f} s",
                  f"Confirmación en el segundo {r['confirmacion_en_archivo_s']} del video"]
    else:
        lines += ['Sin cifra de T90. Motivo de la abstención • '+r['motivo']]
    lines += ['Estancado describe una pausa observable. La recuperación puede reanudarse.',
              'Terminado significa que parece haber alcanzado el 90 % de recuperación del color.']
    return '\n'.join(lines)


if __name__=='__main__':
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('archivo',type=Path)
    cli.add_argument('--texto',action='store_true')
    args = cli.parse_args()
    torch.set_num_threads(1)
    r = read(args.archivo)
    print(describe(r) if args.texto else json.dumps(r,allow_nan=False,indent=2,ensure_ascii=False))

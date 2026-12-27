"""Leer un archivo local sin etiquetas. Capilar 37 es un experimento de laboratorio."""
import argparse
import json
from pathlib import Path
import torch

from observar36 import single
from inferir36 import score
import politica36
from inferir37 import batch, initial_frame, stability
from politica37 import policy, filter_base, decision, check


def read(path, strict=False):
    cfg = policy()
    mode = 'estricto' if strict else 'principal'
    meta, x = single(path)
    result = dict(experimental=True, modo=mode, estado='sin cifra',
                  aviso='Uso experimental sin validación clínica. No indica cuándo detener la grabación.')
    if x is None:
        return dict(result, motivo=meta['reason'])
    q = {k:float(a[0]) for k,a in score(x[None]).items()}
    result.update(retirada_s=meta['onset'], hasta_s=q['end'], centro_px_90x160=meta['contact'])
    base = politica36.decision(q, politica36.load())
    extra = {}
    if 'final' not in base and not filter_base(q,base):
        q.update(stability(x,meta,initial_frame(path)))
        if check(q,cfg['strict'] if strict else cfg['rest']):
            extra = batch(x[None])[0]
    out = decision(q, extra, cfg, mode)
    if 'final' not in out:
        return dict(result, motivo=out['status'], limite_37=out['reason'])
    t, r = out['final'], out['radius']
    return dict(result, estado='estimación experimental', via=out['route'], t90_s=t,
                cruce_en_archivo_s=meta['onset']+t, dispersion_s=out['uncertainty'],
                banda_descriptiva_s=[max(0.,t-r),t+r],
                incertidumbre='Banda empírica de desarrollo. Sin garantía de cobertura en grabaciones reales.')


if __name__ == '__main__':
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('video', type=Path)
    cli.add_argument('--estricto', action='store_true', help='Mayor concordancia con el reposo en lecturas nuevas.')
    opt = cli.parse_args()
    torch.set_num_threads(1)
    print(json.dumps(read(opt.video, opt.estricto), ensure_ascii=False, allow_nan=False, indent=2))

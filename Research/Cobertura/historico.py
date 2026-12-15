"""Regresión opcional en las series 2.1.8. Las escenas pareadas comparten semillas."""
import json
from pathlib import Path
import sys

from evaluar import load, require


def check(root, name, prepare):
    labels = load(root/'build'/(name+'.csv'))
    before = load(root/'antes'/(name+'.jsonl'))
    require(labels.keys()==before.keys(), 'Faltan predicciones originales')
    controls = {k for k,v in labels.items() if v['registro'] in ('control','asimetria')}
    accepted = {k for k,v in before.items() if 'seconds' in v}
    ids = [k for k in labels if k in controls or k in accepted]
    if prepare:
        paths = [str(Path('build')/name/(k+'.mp4')) for k in ids]
        (root/'build'/('otros'+name+'.list')).write_text('\n'.join(paths)+'\n')
        return
    after = load(root/'final'/('otros'+name+'.jsonl'))
    require(set(ids)==after.keys(),'Regresión incompleta')
    for k in accepted:
        require(before[k]=={q:v for q,v in after[k].items() if q!='limits'},
                f'Cambió una lectura en {name} {k}')
    fp = {k for k in controls if 'seconds' in after[k]}
    require(fp == controls.intersection(accepted), 'Cambió un control')
    return dict(videos=len(ids),lecturas_previas=len(accepted),controles=len(controls),
                falsos_positivos=len(fp),casos=sorted(fp))


if __name__ == '__main__':
    root = Path(sys.argv[1]).resolve()
    prepare = sys.argv[2]=='preparar'
    report = {n:check(root,n,prepare) for n in ('prevdetalle','prevpareado','prevprueba')}
    if not prepare:
        (root/'resultados').mkdir(exist_ok=True)
        (root/'resultados'/'historico.json').write_text(json.dumps(report,indent=2)+'\n')
        print(report)

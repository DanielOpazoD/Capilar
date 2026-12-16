"""Visor autónomo de la réplica, sin recursos de red ni vídeo de personas."""
from pathlib import Path
import base64
import json
import sys
from evaluar26 import join,group_by_scene
from confirmar26 import COUNTS
from banco26 import envelope

VARIANTS = ('rapido','lento','otroRapido','otroLento','nuloLento')


def clip(root,r):
    p = r['p']
    curve = [[round(float(y),5) for y in envelope(i/10,r)[:2]] for i in range(151)]
    path = root/'replica/clips'/(r['key']+'.mp4')
    return dict(src='data:video/mp4;base64,'+base64.b64encode(path.read_bytes()).decode('ascii'),
                t=None if r['control'] else r['cfg']['t90'],light=r['gloss'],old=p['old'],
                a=p.get('value'),b=p.get('candidate'),why=p.get('reason','sin soporte'),curve=curve)


def assemble(root,output):
    scenes = []
    for g in group_by_scene(join(root,'replica','segunda')):
        r = g['rapido']
        c = r['cfg']
        scenes.append(dict(id=r['group'],camera=r['camera'],glove=c['glove'],neighbor=c['neighbor'],
                           fps=c['fps'],start=r['onset'],clips={k:clip(root,g[k]) for k in VARIANTS}))
    if len(scenes)!=COUNTS['replica'][0]:
        raise ValueError('Grupo incompleto')
    result = json.loads((output/'Replica.json').read_text())['replica']
    data = json.dumps(dict(scenes=scenes,m=result),ensure_ascii=False,separators=(',',':'),allow_nan=False)
    template = Path(__file__).with_name('visor26.html').read_text()
    (output/'Laboratorio.html').write_text(template.replace('/*DATA*/',data))


if __name__=='__main__':
    assemble(*map(Path,sys.argv[1:3]))

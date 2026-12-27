"""Visores autónomos. Sólo videos sintéticos de la auditoría y de la réplica."""
from pathlib import Path
import base64
import json
import sys
import joblib
from evaluar26 import join,group_by_scene
from auditoria26 import COUNTS,load
from banco26 import envelope

VARIANTS = ('rapido','lento','otroRapido','otroLento','nuloLento')


def clip(root,r,key):
    p = r['p']
    curve = [[round(float(y),5) for y in envelope(i/10,r)[:2]] for i in range(151)]
    path = root/'clips'/(r['key']+'.mp4')
    return dict(src='data:video/mp4;base64,'+base64.b64encode(path.read_bytes()).decode('ascii'),
                t=None if r['control'] else r['cfg']['t90'],light=r['gloss'],old=p['old'],
                a=p.get('dual' if key=='safe' else 'value'),b=p.get(key),curve=curve)


def assemble(root,output,audit):
    if audit:
        split,method,file='auditoria','safe','Laboratorio.html'
        _,limit=joblib.load(root/'cromatico.joblib')
        rows=load(root,split,limit)
        d=json.loads((output/'Auditoria.json').read_text())
        result=dict(total=d['total'].copy(),interval=d['interval'],by=dict(duracion=d['duration']),contrasts=d['paired'])
        result['total']['candidate']=d['total']['safe']
        result['contrasts']['candidate']=d['paired']['safe']
        all_methods=d['total']
        result['other']=[['26B · Duración',all_methods['candidate']],['26C · Dos detectores',all_methods['dual']],
                         ['26D · Dos curvas de cámara',all_methods['tone']]]
        for z in result['by']['duracion'].values():
            z['candidate']=z['safe']
    else:
        split,method,file='replica','candidate','Replica.html'
        rows=join(root,split,'segunda')
        result=json.loads((output/'Replica.json').read_text())['replica']
        result['other']=[]
    scenes = []
    for g in group_by_scene(rows):
        r = g['rapido']
        c = r['cfg']
        scenes.append(dict(id=r['group'],camera=r['camera'],glove=c['glove'],neighbor=c['neighbor'],
                           fps=c['fps'],start=r['onset'],clips={k:clip(root/split,g[k],method) for k in VARIANTS}))
    if len(scenes)!=COUNTS[split][0]:
        raise ValueError('Grupo incompleto')
    data = json.dumps(dict(scenes=scenes,m=result),ensure_ascii=False,separators=(',',':'),allow_nan=False)
    template = Path(__file__).with_name('visor26.html').read_text()
    if audit:
        template=template.replace("val('Capilar 26A'","val('Capilar 26C'")
        template=template.replace('26B · Duración','26E · Filtro de color').replace('26B','26E')
        template=template.replace('Réplica sintética','Auditoría sintética')
        template=template.replace('96 escenas con siete recuperaciones y tres controles cada una. La mitad incluye cambios de balance de blancos y movimiento irregular.',
                                  '120 escenas con siete recuperaciones y cinco controles cada una. Se usaron seis perfiles de cámara. El visor muestra cinco variantes por escena.')
        template=template.replace('Resultados de la réplica completa','Resultados de la auditoría completa')
    (output/file).write_text(template.replace('/*DATA*/',data))


if __name__=='__main__':
    for audit in [False,True]:
        assemble(*map(Path,sys.argv[1:3]),audit)

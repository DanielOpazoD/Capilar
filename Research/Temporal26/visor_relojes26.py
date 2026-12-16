"""Examen posterior. Las curvas se generan con los dos tiempos cruzados del banco."""
import base64
import json
from pathlib import Path
import sys
from cruzados26 import light,VARIANTS
from relojes26 import SPLIT
from auditoria26 import load,ALL
from confirmar26 import BINS
from evaluar26 import group_by_scene,performance
import joblib


def make(root,o):
    _,cut=joblib.load(root/'cromatico.joblib')
    rows=load(root,SPLIT,cut)
    results=json.loads((o/'Relojes.json').read_text())
    main=results['dual']
    scores={k:results[k]['total'] for k in ALL}
    bins={name:{m:performance([r for r in rows if not r['control'] and lo<=r['cfg']['t90']<hi],k)
                for m,k in [('old','old'),('candidate','dual')]} for name,lo,hi in BINS}
    labels=['Capilar 25','26A · Curvas','26B · Duración','26C · Dos detectores','26D · Dos curvas de cámara','26E · Filtro de color']
    table=[[label,scores[k]] for k,label in zip(ALL,labels)]
    info=dict(total=dict(old=scores['old'],candidate=scores['dual']),by=dict(duracion=bins),
              table=table,detail=main)
    def clip(r):
        path=root/SPLIT/'clips'/(r['key']+'.mp4')
        curve=[[round(float(y),5) for y in light(i/10,r)[:2]] for i in range(151)]
        p=r['p']
        return dict(src='data:video/mp4;base64,'+base64.b64encode(path.read_bytes()).decode('ascii'),
                    t=None if r['control'] else r['cfg']['t90'],light=r['gloss'],old=p['old'],
                    a=p.get('candidate'),b=p.get('dual'),curve=curve)
    scenes=[]
    for g in group_by_scene(rows):
        r=g['ab']
        c=r['cfg']
        scenes.append(dict(id=r['group'],camera=r['camera'],glove=c['glove'],neighbor=c['neighbor'],
                           fps=c['fps'],start=r['onset'],clips={k:clip(g[k]) for k in VARIANTS}))
    data=json.dumps(dict(scenes=scenes,m=info),ensure_ascii=False,allow_nan=False,separators=(',',':'))
    t=Path(__file__).with_name('visor26.html').read_text()
    t=t.replace('26B','26C').replace('Réplica sintética','Examen con ruido independiente')
    t=t.replace('¿Cambió el relleno o cambió la luz?', '¿Sigue la sangre o sigue el brillo?')
    t=t.replace('Compara dos grabaciones sincronizadas de una misma escena. El reloj empieza cuando el operador comienza a retirar el dedo.',
                'Al intercambiar las duraciones, el reflejo de un video dura lo que el relleno del otro. El reloj empieza con la retirada del operador.')
    t=t.replace('Cambiar reflejo','Intercambiar tiempos').replace('Cambiar relleno','Quitar reflejo')
    t=t.replace('Resultados de la réplica completa','Resultado del examen completo')
    t=t.replace('96 escenas con siete recuperaciones y tres controles cada una. La mitad incluye cambios de balance de blancos y movimiento irregular.',
                '336 escenas con tres recuperaciones y dos controles cada una. Cada video lleva ruido de sensor independiente. Las flechas comparan 25 con 26C.')
    t=t.replace("val('Capilar 26A'","val('Capilar 26B'").replace("sec(r.light)","(r.light==null?'ausente':sec(r.light))")
    lines=[]
    for line in t.splitlines():
        if line.startswith("$('rows').innerHTML="):
            line="$('rows').innerHTML=M.table.map("+line.split('.map(',1)[1]
        elif line.startswith('const cx='):
            line='const pairInfo=M.detail.pairs;'
        elif line.startswith("$('notes').textContent="):
            line="""$('notes').textContent='26C ordenó correctamente '+pairInfo.ordered+' de '+pairInfo.n+' parejas cruzadas con dos lecturas. Con la misma recuperación y ruido independiente, añadir el reflejo desplazó el resultado '+fmt(pairInfo.median,3)+' s de mediana en '+pairInfo.cleanN+' parejas. La meta es ≤ 0,20 s. La cobertura se calcula sobre todos los videos con relleno.';"""
        elif 'const keys=mode===' in line:
            line=""" const keys=mode===0?['ab','ba']:mode===1?['ab','limpio']:(alt?['ba','ceroA']:['ab','ceroB']);"""
        elif "$('alt').disabled=" in line:
            line=line.replace('mode===2','mode!==2')
        elif 'let labels=' in line:
            line=""" let labels=[['Relleno A','Relleno B'],['Con reflejo','Sin reflejo'],['Con relleno','Control sin relleno']][mode];"""
        elif 'let msg=mode===' in line:
            line=""" let msg=mode===0?'Duraciones intercambiadas. La diferencia de referencia es '+sec(Math.abs(l.t-r.t))+'. ':mode===1?'Mismo T90 con y sin reflejo. ':'Conservamos el reflejo y retiramos la señal de relleno. ';"""
        elif line.startswith("$('scene').value=S.findIndex"):
            line="""$('scene').value=S.findIndex(s=>['ab','ba','limpio'].every(k=>s.clips[k].b!=null)&&Math.abs(s.clips.ab.t-s.clips.ba.t)>1);"""
        lines.append(line)
    (o/'Relojes.html').write_text('\n'.join(lines).replace('/*DATA*/',data))


if __name__=='__main__':
    make(*map(Path,sys.argv[1:3]))

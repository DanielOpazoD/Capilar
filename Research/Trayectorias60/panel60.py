"""Ejemplos ilustrativos sin conexión, seleccionados tras cerrar las dos evaluaciones."""
from base64 import b64encode
from hashlib import sha256
import json,shutil
import numpy as np
import cv2 as cv
from perfil60 import sample
from candidato60 import LABELS,prev
from examen60 import main,files,load_track,results,sealed
from banco60 import HERE,ROOT,OUT,pool_init
from elegido60 import SELECTED

def choice():
    h = sealed()
    cases = [r for k in main.EXAMS for r in results(ROOT,k,h) if r.get('pack')]
    seen = set()
    selections = []
    def add(label,lens,scoring=lambda p,q,r:0):
        cand = []
        for r in cases:
            p,q = [r['predictions'][k] for k in ('59',SELECTED)]
            if r['seed'] in seen or not lens(p,q,r):
                continue
            cand.append((scoring(p,q,r),r))
        if cand:
            r = max(cand,key=lambda item:item[0])[1]
            seen.add(r['seed'])
            selections.append((label,r))
    add('Mejora del reloj',lambda p,q,r:q['hit'] and p['ok'] and not p['hit'],lambda p,q,r:p['error']-q['error'])
    add('Cifra adicional',lambda p,q,r:q['hit'] and not p['ok'])
    add('Giro y reflejo',lambda p,q,r:q['ok'] and r['rotation'] and r['spec'],lambda p,q,r:r['roll51'])
    add('Guante y tres dedos',lambda p,q,r:q['hit'] and r['glove'] and r['n']==3)
    add('Recuperación con pausa',lambda p,q,r:q['ok'] and r['variant']=='reanuda',lambda p,q,r:r['T'])
    add('Retroceso del reloj',lambda p,q,r:p['hit'] and q['ok'] and not q['hit'],lambda p,q,r:q['error']-p['error'])
    add('Detención sin cruce',lambda p,q,r:r['bank']=='final' and r['variant']=='parcial' and not q['value'])
    add('Cruce tardío sin cifra',lambda p,q,r:r['T'] and r['T']>=8. and not q['value'])
    add('Falso positivo',lambda p,q,r:q['fp'] and not r['T'])
    return selections

def item(title,r,i):
    path,p = files(ROOT/r['bank'],r)
    assert r['sha256']==sha256(path.read_bytes()).hexdigest()
    t,im,raw = prev.decode(path)
    z = load_track(p)
    arm = r['predictions'][SELECTED]
    baseline = r['predictions']['59']
    e = arm['value']
    w,a,seq,g = sample(t,raw,z,e)
    assert abs(w['at']-r['pack']['at'])<1.e-6
    info = r['pack']['local']
    if i<=3:
        shutil.copy2(path,OUT/f'Ejemplo-{i}.mp4')
    def picture(time):
        k = np.argmin(abs(time-t))
        assert abs(t[k]-time)<1.e-5
        return b64encode(cv.imencode('.png',im[k])[1]).decode()
    status = 'Sin cifra' if not e else 'Falso positivo' if arm['fp'] else 'Error < 0,50 s' if arm['hit'] else 'Error ≥ 0,50 s'
    b = dict(title=title,id=r['seed'],key=r['key'],n=r['n'],glove=r['glove'],spec=r['spec'],
          status=status,truth=r['T'],old=(baseline['value'] or {}).get('t90'),age=(e or {}).get('t90'),
          error=arm['error'],issue=w['at']-w['onset'],via=(e or {}).get('via60'),info=info,
          images=[picture(k) for k in a['stamps']])
    for k,u in [('sec',a['stamps']-w['onset']),('xy',a['observed']),('oldxy',a['prior']),
        ('q',a['confidence']),('weight',g['weight']/g['weight'].sum(1,keepdims=True)),
        ('clean',g['clean']),('time',a['t']),('signal',seq[:,2])]:
        b[k] = np.round(u.astype(float),5).tolist()
    print(title,r['key'],status,flush=True)
    return b

if __name__=='__main__':
    pool_init()
    cases = [item(a,r,i+1) for i,(a,r) in enumerate(choice())]
    total = json.loads((HERE/'datos/Conjunto.json').read_text())
    data = dict(samples=cases,labels=LABELS,before=total['resumen']['59'],after=total['resumen'][SELECTED])
    (OUT/'Explorar.html').write_text((HERE/'Plantilla60.html').read_text().replace('/*DATOS*/{}',
                      json.dumps(data,allow_nan=False,separators=(',',':'))))

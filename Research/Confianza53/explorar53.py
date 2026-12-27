"""Solo piloto y observaciones fuera de muestra de los relojes. Etiquetas exclusivamente para puntuar."""
import json
from collections import Counter
import numpy as np
from banco53 import ROOT,save
from observar53 import dataset,legacy
from candidato52 import decide
from confianza53 import evaluate,NAMES,load,anticipate,forest
from examenB45 import isolated
from entrenar53 import prepared

def forecast(name):
    if name=='historia':
        rows,d = prepared(name)
        with np.load(ROOT/'particiones.npz') as a:
            z = {k:a[k] for k in a if k not in ('split','ok','target')}
        # El modelo de la ganancia futura se ajustó con estas manos. Su prueba es el piloto.
        f = forest(anticipate(d,z),load(),'w').mean(1)
        z.update(change=f[:,0],worth=f[:,1],confidence=f[:,2])
        for r in rows:
            m = r['reader']
            m['trust'] = [{k:x[j].tolist() for k,x in z.items()} for j in m['ix']]
    elif name=='piloto':
        rows,b = dataset(name)
        evaluate([r['reader'] for r in rows],b)
    else:
        raise ValueError('Solo desarrollo')
    for r in rows:
        m = r['reader']
        e,d = decide(legacy(m,m['calls']))
        r.update(prev=isolated(e,r),before=d)
    save(ROOT/(name+'-prev.json'),rows)
    return rows

def load_data(k):
    assert k in ('historia','piloto')
    return json.loads((ROOT/(k+'-prev.json')).read_text())

def compare(rows):
    print('T90',*NAMES,'top','media','residuo','combinada',flush=True)
    for kind in ['normal','retoma','todos']:
        candidates = []
        for r in rows:
            if not r['prev']['ok'] or kind not in ('todos',r['group']):
                continue
            m = r['reader']
            if r['before']['route']=='51':
                continue
            u = m['trust'][-1 if r['before']['wait'] else 0]
            candidates.append(np.array(u['t']+[u['t'][u['winner']],u['ranked'],u['direct'],u['value']])-r['T'])
        if candidates:
            x = np.array(candidates)
            print(kind,len(x),'MAE',abs(x).mean(0).round(3),'aciertos',(abs(x)<.50).sum(0),flush=True)
    print(Counter((r['before']['route'],r['prev']['fp']) for r in rows if r['prev']['value']),flush=True)

if __name__=='__main__':
    for k in ('piloto','historia'):
        print(k,flush=True)
        compare(forecast(k))

def ready(name):
    from fase53 import predict
    from testigo53 import attach
    from preparar51 import pool_init
    pool_init()
    rows = load_data(name)
    _,b = dataset(name)
    vec = predict(b)
    cache = json.loads((ROOT/(name+'-votos.json')).read_text())
    for r in rows:
        m = r['reader']
        attach(m,b,None,None,cache.get(r['key']))
        for u,i in zip(m['trust'],m['ix'],strict=True):
            u['phase'] = vec[i].tolist()
    save(ROOT/(name+'-ready.json'),rows)

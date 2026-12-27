"""Desarmar la geometría con los mismos promedios y el mismo seguimiento a 9,8 s."""
from concurrent.futures import ProcessPoolExecutor
from unittest.mock import patch
from collections import defaultdict
import csv,os
import numpy as np
from sklearn.metrics import roc_auc_score
from banco58 import BANK,EXAMS,OUT,HERE,ROOT,pool_init,save
from examen58 import sealed,results
from muestras58 import gather
from red58 import predict
import campo58
from huella58 import match,veto
from reconstruir57 import reconstruct

MODELS = ['media','campo','revuelto','residuo','reposo']
ORDER = np.random.default_rng(5886).permutation(25)
TESTS = ('final','luz','doble')

def swapped(a,b):
    rec = reconstruct(a,b)
    alt = dict(rec)
    for k,x in rec.items():
        if x.ndim==3 and x.shape[2]==25:
            alt[k] = x[:,:,ORDER]
    other = a.copy()
    for i in (0,25):
        other[:,:,i:i+25] = a[:,:,i+ORDER]
    with patch.object(campo58,'reconstruct',return_value=rec):
        z = campo58.sequence(a,b)
    with patch.object(campo58,'reconstruct',return_value=alt):
        shuffled = campo58.sequence(other,b)
    # El brazo sin posición recibe exactamente la misma secuencia en ambas pasadas.
    shuffled[:,:,:campo58.MEAN] = z[:,:,:campo58.MEAN]
    return z,shuffled

def measure(k,rows,pool):
    items = [dict(r,predictions={'57':dict(value=None)}) for r in rows]
    data = gather(items,pool,BANK[k][0])
    store = []
    for j in range(0,len(data['idx']),96):
        sl = slice(j,j+96)
        a,b,r,u = [data[f][sl] for f in ('a','b','r','u')]
        z,w = swapped(a,b)
        field,mean,shuffle = predict(z),predict(z,'media58'),predict(w)
        s,t = match(a),veto(a,r,u)
        for i,(p,q,h) in enumerate(zip(field,mean,shuffle,strict=True)):
            row = items[data['idx'][i+j]]
            at = u[i,1]
            yes = row['T'] is not None and row['T']+row['start']<=at+1.e-7
            v = dict(banco=k,mano=row['seed'],video=row['key'],slot=row.get('slot'),tipo=row['variant'],
                brillo=row['spec'],visita=float(at-row['start']),cruzo=int(yes),t90=row['T'],
                media=q['visible'],campo=p['visible'],revuelto=h['visible'],residuo=-float(s[i,1]),
                reposo=-float(t[i,2]) if t[i,0] else None)
            for m,clock in zip(MODELS,(q,p,h)):
                v[m+'_s'] = clock['time']
            store.append(v)
    return store

def metrics(rows):
    info = {}
    for m in MODELS:
        q = [x for x in rows if x[m] is not None]
        y = [x['cruzo'] for x in q]
        auc = float(roc_auc_score(y,[x[m] for x in q])) if len(set(y))==2 else None
        info[m] = dict(n=len(q),completos=sum(y),auc=auc)
        if m in MODELS[:3]:
            err = [abs(x[m+'_s']-x['t90']) for x in q if x['cruzo']]
            info[m].update(mae=float(np.mean(err)) if err else None,aciertos=int((np.array(err)<.5).sum()))
    return info

def compare(items,control):
    vals = defaultdict(list)
    for a,b in items:
        if not (a and b and a['cruzo'] and not b['cruzo']):
            continue
        def success(k):
            x,y = a[k],b[k]
            return float(x>y)+.5*float(x==y)
        vals[a['mano']].append([success('campo'),success(control)])
    if not vals:
        return {}
    # Varias parejas de la misma mano se vuelven a extraer juntas.
    v = np.array([[*np.sum(pair,axis=0),len(pair)] for pair in vals.values()])
    rng = np.random.default_rng(58123)
    w = rng.multinomial(len(v),np.full(len(v),1./len(v)),size=5000)@v
    interval = np.percentile((w[:,0]-w[:,1])/w[:,2],[2.5,97.5])
    a,b,n = v.sum(0)
    return dict(manos=len(v),pares=int(n),campo=a/n,control=b/n,diferencia=(a-b)/n,ic=interval.tolist())

def group(k,rows,output):
    by = {(r['mano'],r['slot']):r for r in output}
    pairs = {}
    shared = 0
    if k=='final':
        original = {(r['seed'],r['slot']):r for r in rows}
        for seed in BANK[k][1]:
            for offset in [0,3]:
                a,b,c = [original[seed,offset+i] for i in range(3)]
                assert a['marks58'][0]==b['marks58'][0]==c['marks58'][0]
                assert b['marks58'][1]==c['marks58'][1]
                shared += 1
        pairs = {'continua':[(0,1),(3,4)],'reanuda':[(2,1),(5,4)],
            'sin_brillo':[(0,1),(2,1)],'brillo':[(3,4),(5,4)]}
    if k in ('luz','doble'):
        pairs = {'brillo':[(1,6),(2,7)]}
    pairs['todos'] = pairs.get('sin_brillo',[])+pairs['brillo']
    values = {}
    for label,spec in pairs.items():
        q = [(by.get((h,i)),by.get((h,j))) for h in BANK[k][1] for i,j in spec]
        values[label] = {m:compare(q,m) for m in ('media','revuelto')}
        values[label]['posibles'] = len(q)
    return dict(trios=shared,n=len(rows),metricas=metrics(output),orden=values)

def main():
    pool_init()
    h = sealed()
    total,summary = [],{}
    with ProcessPoolExecutor(int(os.getenv('NCPU','3')),initializer=pool_init) as pool:
        for k in EXAMS:
            rows = results(k,h)
            data = measure(k,rows,pool)
            print(k,len(data),flush=True)
            if k in TESTS:
                summary[k] = group(k,rows,data)
            total += data
    (HERE/'datos').mkdir(exist_ok=True)
    save(HERE/'datos/Espacio.json',dict(sello=h,todos=metrics(total),series=summary))
    with (OUT/'Mapas.csv').open('w',encoding='utf-8-sig',newline='') as f:
        w = csv.DictWriter(f,fieldnames=list(total[0]))
        w.writeheader()
        w.writerows(total)

if __name__=='__main__':
    main()

"""Control espacial y veto de reposo exclusivos de las ampliaciones."""
import numpy as np
from huella47 import grid
from motor49 import frame,support,channels,light,weights,forest,optical
from memoria56 import predict
from reflejo56 import encode
from registro55 import sample
from candidato55 import EPS
from banco45 import load_track

def stencil(parity):
    u = np.arange(25)
    xy = np.column_stack([u%5,u//5])
    dist = ((xy[:,None]-xy[None])**2).sum(2)
    near = dist+100*(u%2!=parity)[None]
    # Interpolación espacial a partir de un solo conjunto en tablero de ajedrez.
    m = (near==near.min(1,keepdims=True)).astype('f')
    return m/m.sum(1,keepdims=True)

SPLIT = [stencil(k) for k in range(2)]

def prepare(z,at):
    if not z:
        return
    f = frame(z)
    v = sample(z,at)
    if not f or not v or abs(f['at']-at)>EPS or not f['rest'].any():
        return
    a,b = v
    return (a,b,f['rgb'],f['quality'],f['rest'])

def load(job):
    path,t = job
    return prepare(load_track(path),t)

def validate(items):
    a,b,rgb,quality,rest = map(np.stack,zip(*items))
    # Dos pruebas del mismo reloj. No se permite que la malla secundaria
    # reintroduzca valores de la mitad retirada.
    paired = []
    for mask in SPLIT:
        obs = a.copy()
        j = np.einsum('jk,ntkc->ntjc',mask,a[:,:,:25].astype('f'))
        obs[:,:,:25] = obs[:,:,25:50] = np.rint(j).clip(0.,65535.).astype('uint16')
        paired.append(predict(encode(obs,b)))
    x = dict(x=optical(rgb),q=quality)
    features,_ = channels(x,light(),weights('luz'),True)
    estimates = []
    for sign in (-1.,0.,1.):
        pre = rest.copy()
        pre[:,:50,0] += sign/255.
        pre[:,:50,2] -= sign/255.
        g = support(rgb,pre.clip(0.,1.))
        estimates.append(forest(np.c_[features,g],weights('reloj'),'p').mean(1))
    return [dict(halves=[p['time'],q['time']],confidence=[p['visible'],q['visible']],
        margins=h.tolist(),saturation=float(v[4])) for p,q,h,v in zip(*paired,np.stack(estimates,1),quality)]

def eligible(m):
    h = m['h']
    return bool(not m['e'] and not m['e51'] and m['m'] and
                m['reason'] in ('mapa','huella inestable') and h.get('indice',0.)>=.87 and
                h.get('motivo') in ('recuperación ambigua','tiempos discordantes','sensible al reposo'))

def attach(rows,folder,pool):
    from banco56 import files,old
    base = [(r,r['obs56']) for r in rows if r.get('obs56') and not r.get('55') and
            eligible(r.get('primera',r['reader']))]
    for i in range(0,len(base),48):
        part = base[i:i+48]
        jobs = [(files(folder or old.ROOT/r['bank'],r)[1],v['at']) for r,v in part]
        checks = [(v,item) for (_,v),item in zip(part,pool.map(load,jobs)) if item]
        if checks:
            results = validate([item for v,item in checks])
            for (v,_),result in zip(checks,results,strict=True):
                v['check'] = result

if __name__=='__main__':
    import json
    from concurrent.futures import ProcessPoolExecutor
    from muestras56 import previous
    from banco56 import ROOT,save,pool_init
    pool_init()
    v = json.loads((ROOT/'prediccion.json').read_text())
    rows = [dict(r,obs56=v.get(r['key']),**{'55':r['predictions']['55']['value']}) for r in previous()]
    with ProcessPoolExecutor(2,initializer=pool_init) as pool:
        attach(rows,None,pool)
    save(ROOT/'respaldo.json',v)
    print(sum('check' in r for r in v.values()))

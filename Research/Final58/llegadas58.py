"""Análisis exploratorio posterior a la elección. No interviene en el lector ni calibra sus umbrales."""
from concurrent.futures import ProcessPoolExecutor
from collections import defaultdict
import csv
import numpy as np
from scipy.ndimage import gaussian_filter1d
from sklearn.metrics import roc_auc_score
from campo58 import XY,I,J,edges,orthogonal
from banco58 import HERE,OUT,BANK,pool_init,save
from examen58 import results,sealed
from examen58b import results as other,sealed as key,BANK as second
from muestras58 import gather
from reconstruir57 import reconstruct
from huella58 import veto

R = (XY*XY).sum(1)
POS = np.c_[np.ones(25),XY,R-R.mean()]

def arrivals(field,t):
    f = gaussian_filter1d(field,.85,axis=0,mode='nearest')
    first = np.median(f[:3],0)
    last = np.median(f[-4:],0)
    amp = first-last
    noise = np.median(abs(np.diff(f[-7:],axis=0)),0)
    good = amp>np.maximum(1.,4.*noise)
    a = (first-f)/np.maximum(amp,1.)
    yes = a>=.50
    hold = yes[:-2]&yes[1:-1]&yes[2:]
    good &= hold.any(0)
    x = hold.argmax(0)
    v = np.arange(25)
    k = np.maximum(0,x-1)
    part = ((.5-a[k,v])/np.maximum(.0001,a[x,v]-a[k,v])).clip(0.,1.)
    local = t[k]+(t[x]-t[k])*part
    if good.sum()<8:
        return dict(cobertura=float(good.mean()),transito=None,resuelto=False,centro=None)
    def solve(w):
        return np.linalg.lstsq(POS*w[:,None],local*w,rcond=None)[0]
    w = good.astype(float)
    for _ in range(5):
        model = solve(w)
        fit = POS@model
        err = abs(local-fit)
        w = good*np.minimum(1.,1.5*(.015+np.median(err[good]))/(.015+err))
    delta = float(np.ptp(fit[good]))
    ok = good.mean()>=.90 and delta>=3.*np.median(np.diff(t))
    order = ((fit-fit[good].min())/max(.001,delta)).clip(0.,1.)
    # Centro de energía del gradiente en el eje de llegadas. Se considera hasta el
    # primer apagado sostenido posterior al máximo. Se excluyen aristas sin apoyo.
    energy = (f[:,J]-f[:,I])**2*(good[J]&good[I])
    u = energy.sum(1)
    peak = u.argmax()
    low = u<.12*u[peak]
    off = np.where(low[peak:-2]&low[peak+1:-1]&low[peak+2:])[0]
    position = None
    if ok and len(off) and off[0]>0:
        end = peak+off[0]
        center = energy@(.5*(order[J]+order[I]))/np.maximum(u,.00001)
        position = float(center[peak:end].max())
    return dict(cobertura=float(good.mean()),transito=delta,resuelto=bool(ok),centro=position)

def study(name,rows,bank,pool):
    items = [dict(r,predictions={'57':dict(value=None)}) for r in rows]
    data = gather(items,pool,bank['final'][0])
    result = []
    for start in range(0,len(data['idx']),64):
        sl = slice(start,start+64)
        a,b,r,u = [data[k][sl] for k in ('a','b','r','u')]
        rec = reconstruct(a,b)
        x,light = rec['clean'],rec['red']
        _,beta = orthogonal(edges(x),edges(light))
        field = x-beta[:,:,None]*(light-light.mean(2,keepdims=True))
        pre = veto(a,r,u)
        for i,j in enumerate(data['idx'][sl]):
            row = rows[j]
            crossed = int(bool(row['T'] and row['T']+row['start']<=u[i,1]+1.e-7))
            result.append(dict(banco=name,mano=row['seed'],video=row['key'],slot=row['slot'],
                 final=row['variant'],reflejo=row['spec'],cruzo=crossed,
                 contraste=-float(pre[i,2]) if pre[i,0] else None,
                 aristas=-float(pre[i,3]) if pre[i,0] else None,**arrivals(field[i],b[i,:,0])))
    return result

def stats(out):
    valid = [r for r in out if r['aristas'] is not None]
    by = {(r['mano'],r['slot']):r for r in valid}
    pairs = [(by.get((h,i)),by.get((h,j))) for h in set(r['mano'] for r in out)
            for i,j in [(0,1),(2,1),(3,4),(5,4)]]
    pairs = [(x,y) for x,y in pairs if x and y and x['cruzo'] and not y['cruzo']]
    def separate(k):
        y = [r['cruzo'] for r in valid]
        auc = roc_auc_score(y,[r[k] for r in valid])
        win = np.mean([float(a[k]>b[k])+.5*(a[k]==b[k]) for a,b in pairs])
        return dict(auc=float(auc),orden=float(win))
    return dict(n=len(out),resueltos=sum(r['resuelto'] for r in out),centros=sum(r['centro']!=None for r in out),
        salida=sum((r['centro'] or 0.)>=.80 for r in out),reposo=len(valid),pares=len(pairs),
        contraste=separate('contraste'),aristas=separate('aristas'))

def main():
    pool_init()
    with ProcessPoolExecutor(3,initializer=pool_init) as pool:
        a = study('58',results('final',sealed()),BANK,pool)
        b = study('58B',other('final',key()),second,pool)
    summary = {'58':stats(a),'58B':stats(b)}
    print(summary)
    save(HERE/'datos/Llegadas.json',summary)
    with (OUT/'Llegadas.csv').open('w',encoding='utf-8-sig',newline='') as f:
        w = csv.DictWriter(f,fieldnames=list(a[0]))
        w.writeheader()
        w.writerows(a+b)

if __name__=='__main__':
    main()

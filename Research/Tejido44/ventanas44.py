"""Predicciones por ventana. El canal de reposo no modifica el T90 ni genera propuestas."""
from concurrent.futures import ProcessPoolExecutor
import json
import os
import sys
import time
import numpy as np
import torch
from banco44 import ROOT,IDS,samples,save
from estable44 import load
from optica44 import packet,N
from red44 import infer,check,hashes


def summarize(p,tick,ix,a):
    t = a[:,0]
    flag = a[:,2:5].mean(0)
    actual = p['at'][ix]-p['m']['onset']
    y = a[:,6:6+N][:,ix].mean(0)
    prob = a[:,6+N:][:,ix].mean(0)
    k = int(np.argmax(np.r_[0.,np.cumsum(np.clip(y-.10,-.06,.06))]))
    cross = 0.
    if 0<k<len(y):
        ratio = np.clip((y[k-1]-.10)/max(1.e-6,y[k-1]-y[k]),0.,1.)
        cross = float(actual[k-1]+ratio*(actual[k]-actual[k-1]))
    # Contraste entre segmentos de cada zona. El último segmento solo verifica
    # la existencia de cambio. La red decide la localización temporal.
    f = p['f'][ix]
    early = (actual>=.49)&(actual<1.1)
    late = actual>=actual[-1]-.70
    drop = np.median(f[early],0)-np.median(f[late],0)
    return dict(t=float(t.mean()),sd=float(t.std()),scale=float(a[:,1].mean()),passage=float(a[:,5].mean()),
                normal=float(flag[0]),halt=float(flag[1]),empty=float(flag[2]),cross=cross,
                d=float(np.median(y[-5:])),early=float(np.median(y[:5])),
                verified=float(np.min(prob[-4:])),contact=float(drop[1]),all=float(drop[4]),
                tip=float(drop[7]),edge=float(drop[10]),shaft=float(drop[34]),
                onset=p['m']['onset'],first=float(actual[0]),end=float(actual[-1]),
                support=float(len(ix)/(ix[-1]-ix[0]+1)),maxgap=float(np.diff(actual).max()))


def windows(p,end):
    if p is None:
        return None
    m = p['m']
    out = dict(m=m,clock={},guard={})
    ticks = range(m['at'],min(39,int(end+1.e-7))+1)
    masks = []
    for tick in ticks:
        v = p['mask']*(p['at']<=tick+1.e-7)
        ix = np.flatnonzero(v)
        if (len(ix)>=19 and ix[-1]>=29 and ix[0]<8 and
                tick-m['onset']<9. and tick-p['at'][ix[-1]]<1.25):
            masks.append((tick,ix,v))
    if masks:
        x = np.repeat(p['f'][None],len(masks),axis=0)
        pred = infer(x,np.stack([v for _,_,v in masks]))
        for j,(tick,ix,_) in enumerate(masks):
            out['clock'][str(tick)] = summarize(p,tick,ix,pred[:,j])
    if 'veto' in p:
        signals = check(p['veto'])
        for tick in ticks:
            ids = np.flatnonzero((p['absolute']<=tick+1.e-7)&(p['absolute']>tick-1.25)&p['visible'])
            if len(ids)<7 or tick-p['absolute'][ids[-1]]>.30:
                continue
            d,q,s = signals[ids].T
            out['guard'][str(tick)] = dict(d=float(np.median(d)),upper=float(np.quantile(d,.75)),
                        doubt=float(np.median(q)),sigma=float(np.median(s)),n=len(ids))
    return out


def read(name,r):
    folder = ROOT/name/'ventanas'
    return json.loads((folder/(r['key']+'.json')).read_text())


def job(item):
    name,r = item
    torch.set_num_threads(1)
    file = ROOT/name/'ventanas'/(r['key']+'.json')
    if file.exists():
        return
    p = packet(load(name,r))
    # El calendario se limita a las marcas del archivo, nunca a la etiqueta.
    out = windows(p,round((r['length']+r['start'])*r['fps'])/r['fps']-1./r['fps'])
    save(file,out)


if __name__=='__main__':
    with ProcessPoolExecutor(int(os.getenv('NCPU','4'))) as pool:
        for name in sys.argv[1:]:
            folder = ROOT/name/'ventanas'
            folder.mkdir(exist_ok=True,parents=True)
            start = time.monotonic()
            if not (folder/'pesos.json').is_file():
                save(folder/'pesos.json',hashes())
            assert hashes()==json.loads((folder/'pesos.json').read_text())
            group = list(samples(name))
            while len(list((ROOT/name/'estable').glob('*.npz')))<len(group):
                if time.monotonic()-start>1400:
                    raise TimeoutError(name)
                time.sleep(2)
            list(pool.map(job,((name,r) for r in group)))
            print(name,len(group),round(time.monotonic()-start,1),flush=True)

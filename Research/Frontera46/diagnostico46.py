"""Distinguir información del sensor, calibración anatómica y decisión en un archivo."""
from concurrent.futures import ProcessPoolExecutor
from collections import defaultdict
import json
import cv2
import numpy as np
from scipy.optimize import brentq
from banco46 import ROOT,save,baseline,curve
from anclas46 import SOURCE,DEST
from simular33 import motion

def ranking(a):
    # Columnas por mano. La primera es el déficit de la detención al 89 %.
    n = len(a)
    x,y = np.asarray(a).T
    u = (x[:,None]>y[None,:]).astype(float)+.5*(x[:,None]==y[None,:])
    g = np.random.default_rng(46680)
    w = g.multinomial(n,np.ones(n)/n,3000)/n
    ci = np.percentile(np.sum((w@u)*w,1),[2.5,97.5])
    return dict(n=n,auc=float(u.mean()),ci=ci.tolist(),paired=float(np.diag(u).mean()),
                p50=[float(np.median(x)),float(np.median(y))])

def anchors():
    series = [json.loads((DEST/f'{seed}.json').read_text()) for seed in SOURCE]
    assert len(set(r['video'] for a in series for r in a))==len(series)*2
    assert all(a['level']==.11 and b['level']==.1 for a,b in series)
    keys = ('estimated','assisted','ideal')
    use = [pair for pair in series if all(v[k] is not None for v in pair for k in keys)]
    res = {k:ranking([[u[k] for u in a] for a in use]) for k in keys}
    res['all_ideal'] = ranking([[u['ideal'] for u in a] for a in series])
    return res

def pixels(pair):
    a,b = pair
    assert a['group']=='parcial' and b['group']=='frontera'
    t = b['T']+4.45
    i = int(np.floor((b['start']+t)*b['fps']))
    xy = (b['center']+motion(np.array([i/b['fps']-b['start']]),b)[0])*(b['width']/90)
    imgs = []
    # Cuadro del mismo reloj, nunca una ventana elegida por su contraste.
    for q in (a,b):
        v = cv2.VideoCapture(str(ROOT/'limite'/'clips'/(q['key']+'.mp4')),
                            cv2.CAP_FFMPEG,[cv2.CAP_PROP_N_THREADS,1])
        v.set(cv2.CAP_PROP_POS_FRAMES,i)
        ok,frame = v.read()
        assert ok and abs(v.get(cv2.CAP_PROP_POS_FRAMES)-i-1)<.01
        v.release()
        imgs.append(frame)
    delta = np.abs(np.subtract(*imgs,dtype=float))
    y,x = np.indices(delta.shape[:2])
    m = (x-xy[0])**2+(y-xy[1])**2<(6*b['width']/90)**2
    return [float(delta[m].mean()),float((delta[m]==0).all(1).mean()),*delta[m].mean(0).tolist()]

def samples(a):
    return dict(n=len(a),median=float(np.median(a)),q=np.percentile(a,[25,75]).tolist(),
                half=sum(bool(v>.5) for v in a))

def study():
    pack = {n:json.loads((ROOT/n/'lecturas.json').read_text()) for n in ('limite','general')}
    pairs = list(zip(pack['limite'][::2],pack['limite'][1::2],strict=True))
    common = json.loads((ROOT/'limite'/'pixeles.json').read_text())
    prefix = 0
    count = 0
    affected = 0
    same = 0
    times = []
    for (a,b),p in zip(pairs,common,strict=True):
        assert a['seed']==b['seed']==p['seed']
        va,vb = (q['forecast']['steps'] for q in (a,b))
        together = 0
        for i in range(7,int(p['end'])+1):
            x,y = [q.get(str(i)) for q in (va,vb)]
            assert (x is None)==(y is None)
            if x is not None:
                assert np.allclose(x,y,atol=1.e-6,rtol=0.)
                together += 1
        prefix += together
        count += int(together>0)
        first = a['forecast']['first']
        if first and first['at']<=p['end']:
            assert first==b['forecast']['first']
            same += 1
        times.append(b['T']-brentq(lambda u:float(curve(u,b))-.11,0.,b['T']))
    out = dict(anchors=anchors(),paired_steps=prefix,paired_hands=count,same_first=same,
               frames=sum(p['frames'] for p in common),stops=samples(times))
    for name,seq in [('continuas',[r for r in pack['general'] if r['group']=='normal']),
                     ('sin_pausa',[b for a,b in pairs])]:
        diff = [r['duration']-brentq(lambda u:float(baseline(u,r))-.11,0.,r['duration']) for r in seq]
        out[name] = samples(diff)
    with ProcessPoolExecutor(5) as pool:
        d = np.asarray(list(pool.map(pixels,pairs)))
    out.update(pixel_p50=np.median(d,0).tolist(),pixel_q=np.percentile(d[:,0],[25,75]).tolist())
    save(ROOT/'diagnostico.json',out)

if __name__=='__main__':
    study()

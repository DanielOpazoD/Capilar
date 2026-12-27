"""Diagnóstico óptico con una referencia del 10 % imposible de conocer en una toma real."""
from concurrent.futures import ProcessPoolExecutor
from collections import defaultdict
import csv
import os
import cv2 as cv
import numpy as np
from scipy.optimize import isotonic_regression
from simular35 import ROOT,Moving,motion
from laboratorio35 import manifest,save,report
from evaluar33 import weights,bounds


class Reference(Moving):
    def profile(self,t,r):
        return np.where(t<0,1.,.1)


def cross(t,y):
    # La igualdad con la referencia corresponde al T90. No extrapolar.
    z=isotonic_regression(y,increasing=False).x
    k=np.flatnonzero(z<=0.)
    if not len(k) or k[0]==0:
        return None
    j=k[0]
    return float(t[j-1]+(t[j]-t[j-1])*z[j-1]/(z[j-1]-z[j]))


def measure(file,coords,t,weights):
    cap=cv.VideoCapture(str(file),cv.CAP_FFMPEG,[cv.CAP_PROP_N_THREADS,1])
    result=[]
    try:
        for j in range(len(t)):
            ok,frame=cap.read()
            if not ok:
                raise ValueError('Cuadros de referencia insuficientes')
            if t[j]<.65:
                continue
            px,py=coords[j]
            # La máscara interna y el movimiento proceden del simulador.
            # Leer luminancia decodificada, nunca la curva objetivo.
            level=cv.cvtColor(frame,cv.COLOR_BGR2GRAY)
            y=cv.remap(level,px,py,cv.INTER_LINEAR,borderMode=cv.BORDER_REPLICATE)
            result.append(float(y.ravel()@weights))
    finally:
        cap.release()
    return np.array(result)


def one(group):
    original=group['b']
    folder=ROOT/'ideal'
    cfg=dict(original,key='ref-'+str(original['seed']),T=None,noise=original['noise']+8787)
    scene=Reference(cfg)
    scene.render(cfg,folder)
    ix,(b,c,e),_=scene.layers[scene.target]
    w=cfg['width']
    level=(b+.2*cfg['amp']*c+.03*cfg['amp']**2*e)[:,1]
    keep=level>=.50*level.max()
    weighted=level[keep].astype(float)
    weighted/=weighted.sum()
    y,x=np.divmod(ix[keep],w)
    fps=cfg['fps']
    t=np.arange(-round(cfg['start']*fps),round(cfg['length']*fps))/fps
    delta=motion(t,cfg)*w/90.
    coordinates=[((x+dx).astype('f')[:,None],(y+dy).astype('f')[:,None]) for dx,dy in delta]
    ref=measure(folder/(cfg['key']+'.mp4'),coordinates,t,weighted)
    answer={}
    for kind in ('a','b','c','ruido'):
        r=group[kind]
        assert all(cfg[k]==r[k] for k in ('neighbor','sweep','amp','length','phase2','fps','start','target'))
        sig=measure(ROOT/'examen'/'clips'/(r['key']+'.mp4'),coordinates,t,weighted)
        v=cross(t[t>=.65],sig-ref)
        row=dict(bank='ideal',group=r['seed'],kind=kind,T=r['T'],crf=r['crf'])
        if v is not None:
            row['estimate']=v
        answer[kind]=row
    return answer


def summary(groups):
    def diff(kinds):
        ab=[(g[a],g[b]) for g in groups for a,b in kinds if 'estimate' in g[a] and 'estimate' in g[b]]
        if not ab:
            return {'both':0}
        w,ix=weights([a for a,b in ab])
        w=w[:,ix]
        t=np.array([b['T']-a['T'] for a,b in ab])
        y=np.array([b['estimate']-a['estimate'] for a,b in ab])
        return dict(both=len(ab),true=float(t.mean()),estimated=float(y.mean()),slope=float(t@y/(t@t)),
                    ci=bounds((w@(y*t))/(w@(t*t))),order=int(sum(y>0.)))
    return dict(clips=report([g[k] for g in groups for k in 'abc'],'estimate'),
                common=diff([('a','b'),('b','c')]),noise=diff([('a','ruido'),('ruido','c')]))


def run():
    (ROOT/'ideal').mkdir(exist_ok=True)
    families=defaultdict(dict)
    for r in manifest('examen').values():
        if r['seed']<=740064:
            families[r['seed']][r['kind']]=r
    assert len(families)==64
    with ProcessPoolExecutor(int(os.getenv('NCPU','2'))) as pool:
        groups=[]
        for g in pool.map(one,families.values()):
            groups.append(g)
            if len(groups)%8==0:
                print('Controles de referencia',len(groups),flush=True)
    d=dict(total=summary(groups),crf16a21=summary([g for g in groups if g['b']['crf']<22]),
           crf22a27=summary([g for g in groups if g['b']['crf']>=22]))
    save(ROOT/'ideal.json',d)
    with (ROOT/'ideal.csv').open('w',encoding='utf-8-sig',newline='') as f:
        writer=csv.DictWriter(f,['bank','group','kind','T','crf','estimate'])
        writer.writeheader()
        for g in groups:
            writer.writerows(g.values())
    print(d['total'],flush=True)


if __name__=='__main__':
    run()

"""Inferencia ciega. Ninguna función recibe sexo, lado, máscara, duración ni contacto verdaderos."""
from pathlib import Path
import argparse
import json

import numpy as np
import torch

from leer import sample
from extraer import onset, tips
from observar30 import observe_samples, pose
from senal30 import features, usable
from predecir31 import capture, outputs, parameters
from red32 import load, predict
from escena32 import reduced, W, H
from reloj32 import adapt

BUILD = Path(__file__).resolve().parents[2]/'build'


def localize(frames,net,extra=()):
    t,im,seed,_ = frames
    j = onset(t,im,seed)
    dt = t-t[j]
    # El momento de presión se toma del archivo. Nunca recortar con el reloj del banco.
    if dt[0]>-.25 or dt[-1]<.60:
        return None
    pre = np.argmin(abs(dt+.38))
    desired = np.r_[.55,np.arange(.8,dt[-1],.4),dt[-1],extra]
    times = np.unique(np.argmin(abs(desired[:,None]-dt),axis=1))
    before = reduced(im[pre,:,:,::-1])
    x = np.stack([np.concatenate([before,reduced(im[k,:,:,::-1])],2) for k in times])
    c,m,labels = predict(net,x)
    # Soporte de contacto en la máscara previa y de pulpejo tras descubrir la zona.
    yy,xx = np.indices((H,W))
    d = ((xx+.5)*90/W-.5-c[:,0,None,None])**2+((yy+.5)*128/H-.5-c[:,1,None,None])**2
    near = d<=7**2
    overlap = (near & (labels[:,0]>=4)).sum((1,2))/near.sum((1,2))
    pad = (near & (labels[:,1]==1)).sum((1,2))/near.sum((1,2))
    return dict(onset=t[j],time=t[times],center=c,mass=m,before=overlap,after=pad,
                mask=labels[-1,1],images=times,pre=pre)


def anchor(final,z):
    c = z['center'][-1]
    options = tips(final)
    if options:
        q = min(options,key=lambda a:np.linalg.norm(c-a[:2]))
        if np.linalg.norm(c-q[:2])<=.72*q[2]:
            return q
    # Si el detector de contornos pierde una punta, estimar el radio con el área segmentada.
    x,y = map(int,np.rint(c))
    if not (6<=x<=83 and 12<=y<=108):
        return None
    radius = float(np.clip(np.sqrt(np.sum(z['mask']==1)*90*128/(W*H*3.75)),8,20))
    return x,y,radius


def identity(o,z):
    if z is None or 'xy' not in o:
        return ['sin trayectoria']
    raw = o['xy']+np.asarray(o['pose'][3:5])*o['tip'][2]
    dt = z['time'][:,None]-o['onset']-o['t']
    i = np.argmin(abs(dt),axis=1)
    d = np.linalg.norm(z['center']-raw[i],axis=1)
    fail = []
    if np.max(np.min(abs(dt),axis=1))>.24 or np.diff(o['t']).max()>.45:
        fail.append('hueco temporal')
    if np.min(z['mass'])<.55 or np.min(z['after'])<.55:
        fail.append('pulpejo ambiguo')
    if np.median(z['before'])<.52:
        fail.append('presión sin confirmar')
    if np.max(d)>10.:
        fail.append('desacuerdo de sitio')
    if np.linalg.norm(np.diff(z['center'],axis=0),axis=1).max(initial=0)>8.:
        fail.append('salto de sitio')
    return fail


def trace(o,z):
    q = dict(reasons=identity(o,z),usable=bool(usable(o)),t90=None)
    if 'xy' in o:
        q.update(time=(o['t']+o['onset']).tolist(),
                 center=(o['xy']+np.asarray(o['pose'][3:5])*o['tip'][2]).tolist())
    return q,features(o) if q['usable'] else None


def tracks(path,work):
    frames = sample(path)
    z = localize(frames,load(work/'partes32.pt'))
    model = pose(work.parent/'r24')
    old = observe_samples(frames,model)
    new = {}
    if z is not None:
        tip = anchor(frames[1][-1],z)
        if tip is not None:
            new = observe_samples(frames,model,anchor=tip)
    a,x = trace(old,z)
    b,y = trace(new,z)
    anatomy = {} if z is None else {k:z[k].tolist() for k in ('time','center','before','after','mass')}
    start = old.get('onset') if z is None else z['onset']
    entry = dict(start=None if start is None else float(start),net=anatomy,old=a,new=b)
    return entry,x,y


def timed(entries,work,*,adapt_clock=True):
    lab = work.parent/'r31'
    admitted = [(record[k],f) for record,x,y in entries for k,f in [('old',x),('new',y)] if f is not None]
    if admitted:
        points,curves = zip(*admitted,strict=True)
        out = outputs(capture(work.parent/'r30',lab,np.stack(curves),False),parameters(lab,31))
        for p,result in zip(points,out,strict=True):
            if result is not None:
                p['t90'] = result['t90_s']
                p['interval'] = result['intervalo_s']
    if adapt_clock:
        candidates = [(r,y) for r,_,y in entries if r['new']['t90'] is not None and not r['new']['reasons']]
        if candidates:
            values,curves = zip(*candidates,strict=True)
            times = adapt(work,np.stack(curves),[v['new']['t90'] for v in values])
            for r,s in zip(values,times,strict=True):
                r['estimate32'] = float(s)
    return [record for record,_,_ in entries]


def routes(record):
    baseline,guided = record['old'],record['new']
    return dict(base=baseline['t90'],
                veto=baseline['t90'] if not baseline['reasons'] else None,
                guia=guided['t90'],
                verificada=guided['t90'] if not guided['reasons'] else None,
                final32=record.get('estimate32'))


def analyze(path,work=BUILD/'r32'):
    r = timed([tracks(path,work)],work)[0]
    info = routes(r)
    reasons = list(r['new']['reasons'])
    if not r['new']['usable']:
        reasons.append('seguimiento corto o incompleto')
    elif r['new']['t90'] is None:
        reasons.append('señal insuficiente para el detector')
    return dict(aviso='Laboratorio de simulación sin validación clínica.',retirada_s=r['start'],
                comparacion_s=info,motivos=reasons,
                seguimiento_s=(r['new'].get('time',[0])[-1]-r['start']) if 'time' in r['new'] and r['start'] is not None else None,
                puntos_observados=len(r['net'].get('time',[])))


if __name__=='__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('archivo',type=Path)
    ap.add_argument('salida',type=Path)
    args = ap.parse_args()
    torch.set_num_threads(2)
    result = analyze(args.archivo)
    with args.salida.open('x') as f:
        print(json.dumps(result,ensure_ascii=False,allow_nan=False,indent=2),file=f)

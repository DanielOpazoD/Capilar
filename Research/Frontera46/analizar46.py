"""Analizar localmente un MP4. No confundir las hipótesis con una medición."""
from pathlib import Path
import argparse,json
import numpy as np
import torch
from banco46 import decode,initial_frame,cached,read,extract,convert
from politica44 import timeline as prior
from politica45 import config,observations
from consenso45 import event
from doble45 import decide,scale
from optica46 import signal,check_rest,encode
from trayectoria46 import paths
from neurona46 import infer
from bosque46 import readings,load
from reloj46 import predict,combine,load as clock
from politica46 import original_point,policy,prospective
from analizarB45 import matches

ARMS = ('44','45D','45E','46','46B')

def process(old,views,z,last):
    s = signal(z)
    f = check_rest(z,s)
    vis = readings(s,f,views,load())
    m = s['m'] if s else None
    profile = paths(s,range(7,int(np.floor(last+1.e-7))+1))
    nn = infer(profile)
    valid = [v for v in views if v['at'] in profile and encode(s,None,v,views) is not None]
    if valid:
        arr = np.stack([encode(s,None,v,views)[0] for v in valid]).astype('f')
        shape = np.stack([profile[v['at']] for v in valid])
        for v,u in zip(valid,predict(combine(arr,shape),clock()),strict=True):
            nn[v['at']].extend(u.tolist())
    ref = event(old,views,z)
    a = original_point(ref,{v['at']:(v,x) for v,x in vis},nn,m)
    b = policy(ref,vis,nn,m)
    events = dict(zip(ARMS,(old,decide(old,views,z,scale()),ref,a,b),strict=True))
    assert not ((a is None)!=(ref is None) or (a and a['at']!=ref['at']))
    return events,dict(first=prospective(nn,m),steps={str(k):v[:7] for k,v in nn.items()},
                       onset=m['onset'] if m else None,
                       checks={str(v['at']):float(z[5]) for v,z in vis})

def measure(t,im,raw,rest):
    if not len(t) or t[-1]<7. or not np.isfinite(t).all() or np.any(np.diff(t)<=0.):
        return dict.fromkeys(ARMS),dict(first=None,steps={},onset=None,checks={})
    seq = convert(cached(t,im,raw,rest))
    z = read(t,im,raw,rest)
    inp = extract(seq,z,t[-1])
    base = list(prior(seq,inp['w'],inp['rest'],config()['previous']))
    return process(base[-1]['event'] if base else None,observations(seq,inp),z,t[-1])

def compare(path):
    t,im,raw = decode(path)
    rest = initial_frame(path)
    es,f = measure(t,im,raw,rest)
    at = {e['at'] for e in es.values() if e}
    if f['first']:
        at.add(f['first']['at'])
    checks = {}
    for tick in at:
        n = np.searchsorted(t,tick+1.e-7,side='right')
        checks[tick] = measure(t[:n],im[:n],raw[:n],rest)
    readings = {}
    for k,e in es.items():
        value = checks[e['at']][0][k] if e else None
        if value and matches(e,value):
            readings[k] = dict(t90_s=e['t90'],retirada_s=e['onset'],confirma_s=e['at'],
                 banda_descriptiva=[max(0.,e['t90']-e['interval']),e['t90']+e['interval']],
                 contacto=e['contact'])
        else:
            readings[k] = 'Sin cruce reproducible confirmado'
    guess = f['first']
    if guess:
        g = checks[guess['at']][1]['first']
        if not g or abs(g['prediction']-guess['prediction'])>1.e-4:
            guess = None
    return dict(aviso='Investigación sin validación clínica. Un pronóstico puede fallar o no producirse el cruce.',
                mediciones=readings,hipotesis_historica_sin_valor_de_medicion=guess)

if __name__=='__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('video',type=Path)
    torch.set_num_threads(1)
    print(json.dumps(compare(parser.parse_args().video),ensure_ascii=False,indent=2,allow_nan=False))

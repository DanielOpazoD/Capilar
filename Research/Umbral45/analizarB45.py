"""Lectura experimental de un video con las tres políticas fijas de la ronda 45."""
import argparse
import json
from pathlib import Path
import numpy as np
import torch
from banco45 import decode,initial_frame
from comparar44 import cached
from estable44 import read
from entradas45 import convert,extract
from politica44 import timeline as prior
from politica45 import config,observations,timeline,SLOW
from pausa45 import event,read_model

ARMS = ('45','45B','45C')


def complete(e,m):
    if e and e['branch']==SLOW:
        assert m and m['at']<=e['at']
        return dict(e,onset=m['onset'],contact=m['contact'],radius=m['radius'],
                    instant=m['onset']+e['t90'])
    return e


def predict(path,views,m):
    a = list(timeline(path,views,m,config()))[-1]['event'] if path else None
    original = path[-1]['event'] if path else None
    b,c = [complete(event(original,views,read_model(),k),m) for k in ARMS[1:]]
    assert (not a and not b) or (a and b and a['at']==b['at'] and a['branch']==b['branch'])
    assert not c or ((a and c['at']==a['at']) or (original and original['at']==c['at']))
    return dict(zip(ARMS,(a,b,c),strict=True))


def measure(t,im,raw,rest):
    if not len(t) or t[-1]<7. or not np.isfinite(t).all() or np.any(np.diff(t)<=0.):
        return dict.fromkeys(ARMS)
    seq = convert(cached(t,im,raw,rest))
    inp = extract(seq,read(t,im,raw,rest),t[-1])
    path = list(prior(seq,inp['w'],inp['rest'],config()['previous']))
    return predict(path,observations(seq,inp),inp['m'])


def matches(a,b):
    if not a or not b:
        return a is b
    return (all(a[k]==b[k] for k in ('at','onset','contact','branch','radius'))
            and max(abs(a[k]-b[k]) for k in ('t90','interval','instant'))<.0001)


def compare(path):
    t,im,raw = decode(path)
    rest = initial_frame(path)
    values = measure(t,im,raw,rest)
    checked = {}
    for tick in {e['at'] for e in values.values() if e}:
        n = np.searchsorted(t,tick+1.e-7,side='right')
        checked[tick] = measure(t[:n],im[:n],raw[:n],rest)
    out = {}
    for k,e in values.items():
        x = checked[e['at']][k] if e else None
        if not matches(e,x) or not e:
            out[k] = dict(motivo='sin cruce confirmado y reproducible')
            continue
        out[k] = dict(t90_s=x['t90'],banda_s=[max(0.,x['t90']-x['interval']),x['t90']+x['interval']],
                 retirada_s=x['onset'],confirmacion_s=x['at'],contacto=x['contact'],via=x['branch'])
    return dict(aviso='Investigación local, sin validación clínica.',lecturas=out)


if __name__=='__main__':
    arg = argparse.ArgumentParser(description=__doc__)
    arg.add_argument('video',type=Path)
    torch.set_num_threads(1)
    print(json.dumps(compare(arg.parse_args().video),ensure_ascii=False,indent=2,allow_nan=False))

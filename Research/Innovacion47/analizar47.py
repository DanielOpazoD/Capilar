"""Lector experimental para video individual y registro de pronósticos vencidos."""
from pathlib import Path
import argparse,json
import numpy as np
import torch
from banco47 import decode,initial_frame,read,cached,extract,convert
from analizar46 import process as prior
from analizarB45 import matches
from politica44 import timeline
from politica45 import config,observations
from desarrollo47 import history
from decidir47 import event
from rapido47 import brief,fast
from senal47 import packet,SITES
from ciclo47 import predict
from fases47 import predict as routes,weights
from pronostico47 import rows
from calibrar47 import metrics

ARMS = ('45E','46','46B','sin','reloj','47','47B')

def process(seq,inp,z,last,full=False):
    base = list(timeline(seq,inp['w'],inp['rest'],config()['previous']))
    old = base[-1]['event'] if base else None
    views = observations(seq,inp)
    previous,_ = prior(old,views,z,last)
    original = previous['46']
    events = {k:previous[k] for k in ARMS[:3]}
    vis = history(views,z)
    s = packet(z,last)
    p = predict(s)
    phase = routes(s,p,vis,weights())
    events['47'] = event(original,vis,s,p,phase)
    events['reloj'] = event(original,vis,s,p,phase,cut=2.)
    if full:
        blind = predict(s,True)
        alt = routes(s,blind,vis,weights(),True)
        events['sin'] = event(original,vis,s,blind,alt,blind=True)
        b = event(original,vis,s,p,phase,cut=.93,low=.40,mode=2)
        quick = fast(brief(seq,inp),s,p)
        events['47B'] = quick if quick and (not b or quick['at']<b['at']) else b
    return events,rows(s,p),metrics(s,p)

def measure(t,im,raw,rest,full=False):
    if not len(t) or t[-1]<7. or not np.isfinite(t).all() or np.any(np.diff(t)<=0.):
        return dict.fromkeys(ARMS),[],{}
    seq = convert(cached(t,im,raw,rest))
    z = read(t,im,raw,rest)
    inp = extract(seq,z,t[-1])
    return process(seq,inp,z,t[-1],full)

def compare(path,report=None):
    t,im,raw = decode(path)
    rest = initial_frame(path)
    events,trace,_ = measure(t,im,raw,rest)
    e = events['47']
    result = dict(estado='sin cruce confirmado',t90_s=None)
    if e:
        n = np.searchsorted(t,e['at']+1.e-7,side='right')
        replay = measure(t[:n],im[:n],raw[:n],rest)[0]['47']
        if matches(replay,e):
            result = dict(estado='cruce confirmado por el modelo experimental',t90_s=e['t90'],
                    retirada_s=e['onset'],confirmacion_en_video_s=e['at'],contacto=e['contact'],
                    via=e.get('clock47',e['branch']),
                    banda_descriptiva_s=[max(0.,e['t90']-e['interval']),e['t90']+e['interval']])
        else:
            result['estado'] = 'cierre no reproducible'
    if report:
        if path.resolve()==report.resolve() or report.suffix.lower()!='.json':
            raise ValueError('Usar un archivo JSON diferente del video')
        with report.open('x') as f:
            json.dump(dict(canales=SITES,unidades='100 por cambio logarítmico relativo',
                    medicion=result,visitas=trace),f,allow_nan=False,ensure_ascii=False)
    return dict(aviso='Investigación sin validación clínica. La predicción de color no confirma un T90.',
                medicion=result,pronosticos=len(trace)*3,
                verificados=sum(len(q['verified']) for q in trace),
                ultimo_estado_optico=trace[-1]['state'] if trace else 'sin rastro utilizable')

if __name__=='__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('video',type=Path)
    parser.add_argument('--registro',type=Path,help='Guardar cada visita en un JSON nuevo')
    args = parser.parse_args()
    torch.set_num_threads(1)
    print(json.dumps(compare(args.video,args.registro),allow_nan=False,ensure_ascii=False,indent=2))

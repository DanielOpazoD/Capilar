"""Láminas de auditoría independientes. La opción privada se guarda fuera del repositorio."""
import csv
import json
from pathlib import Path
import sys

import numpy as np

from banco32 import Hand,translation
from grafico32 import tracks as get,uri,DEMO
from retirada32 import relative_motion
from seguir32 import sample,tracks,load
from testigo32 import witness


def number(v):
    return f'{v:.2f}'.replace('.',',')+' s'


def series(t,trajectory,threshold):
    if 'time' not in trajectory:
        return [None]*len(t)
    times = np.array(trajectory['time'])
    idx = np.argmin(abs(t[:,None]-times),axis=1)
    return [trajectory['center'][i] if abs(times[i]-sec)<.002 and sec>=threshold else None
            for sec,i in zip(t,idx,strict=True)]


def case(work,path,truth,p,heading,caption,accepted):
    frames = sample(path)
    t,im,_,_ = frames
    start = p['start']
    mark = start-.38
    before = np.argmin(abs(t-mark))
    prior,_ = witness(im[before],load(work/'testigo32.pt'))
    t0 = start+.50
    previous = relative_motion(frames,load(work/'partes32.pt'))
    # La hoja privada conserva las muestras de búsqueda hasta el primer punto
    # descubierto. Nunca dibujar la posición visual como si se viese bajo el operador.
    threshold = t0 if truth else max(t0,(previous['start'] or start)+.22)
    target = [None]*len(t)
    if truth:
        h = Hand(truth['seed'])
        a = h.centers[truth['target']]+translation(t-truth['start'],h,truth['kind'])
        target = [v.tolist() if sec>=truth['start']+.50 else None for sec,v in zip(t,a,strict=True)]
    stops = [['Contacto',float(t[before])],['Inicio del reloj',start]]
    if not truth and previous['start'] is not None:
        stops.append(['Movimiento relativo',previous['start']])
    stops.append(['Pulpejo visible',threshold+.07])
    if accepted:
        stops.append(['T90 estimado',start+accepted])
    if truth and truth['T'] is not None:
        stops.append(['T90 simulado',truth['start']+truth['T']])
    return dict(title=heading,note=caption,times=t.tolist(),frames=[uri(v) for v in im],stops=stops,
                start=start,end=accepted,simulated=truth['T'] if truth else None,prior=prior.tolist(),
                sample=series(t,p['new'],threshold),target=target,contact=int(before),private=not truth)


def save(cases,path):
    template = Path(__file__).with_name('visor32.html').read_text()
    html = template.replace('/*CASOS*/',json.dumps(cases,ensure_ascii=False,allow_nan=False))
    path.write_text(html)
    if cases[0]['private']:
        path.chmod(0o600)


def generate(work,out,private=None):
    if private:
        p,_,_ = tracks(private,work)
        a = relative_motion(sample(private),load(work/'partes32.pt'))
        note = 'El detector inicial marcó '+number(p['start'])+'. '
        if a['bracket']:
            note += 'El movimiento relativo del operador apareció entre '+number(a['bracket'][0])+' y '+number(a['bracket'][1])+'. '
        note += 'El seguimiento tras la retirada es demasiado corto para este lector. El círculo indica una estimación visual del centro, sin identidad de tejido confirmada.'
        save([case(work,private,None,p,'El inicio de tu maniobra',note,None)],out/'Revision-local.html')
        return
    data = {r['key']:r for r in csv.DictReader((out/'Testigo.csv').open(encoding='utf-8-sig'))}
    examples = [(DEMO,'Dos dedos con guante','Se recuperan los dos dedos a ritmos distintos. El modelo conserva el sitio de contacto y estima bien el tiempo.'),
                ('9620a8489c6f6f6bfdd3','Acertó el sitio y adelantó el final','La zona sigue sobre el pulpejo correcto. El reloj se adelanta casi dos segundos. El seguimiento por sí solo no garantiza la precisión temporal.'),
                (next(k for k,r in data.items() if not r['T'] and r['final32']),'Una confusión que terminó en rechazo','Solo cambia el color del vecino. La primera red lo sigue por error. La red que vio únicamente el contacto detecta la discrepancia y bloquea la cifra.')]
    cases = []
    for key,title,note in examples:
        path,r,p = get(work,'previa0',key)
        v = data[key]['testigo']
        cases.append(case(work,path,r,p,title,note,float(v) if v else None))
    save(cases,out/'Capilar32.html')


if __name__=='__main__':
    generate(*map(Path,sys.argv[1:]))

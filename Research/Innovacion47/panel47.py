"""Visor del dominio de 0 a 10 s con coordenadas de los parches de la toma."""
from hashlib import sha256
from pathlib import Path
import json,shutil
import numpy as np
import torch
from banco47 import ROOT,OUT,curve
from banco45 import load_track
from examenB45 import isolated
from huella47 import grid
from seguimiento47 import chronology,packet,predict

CASES = [('mapa',1475067,2,'01  ·  Relleno sin reflejo añadido'),
         ('mapa',1475067,3,'02  ·  Relleno y reflejo'),
         ('mapa',1475067,1,'03  ·  Solo reflejo'),
         ('mapa',1475067,0,'04  ·  Sin ambos cambios'),
         ('mapa',1475052,2,'05  ·  Rápido con tres dedos'),
         ('plazo',1476001,2,'06  ·  Detención al 89 %'),
         ('plazo',1476001,1,'07  ·  Pausa y reanudación')]

def sample(bank,hand,num,label):
    folder = ROOT/bank
    r = json.loads((folder/f'{hand}.json').read_text())[num]
    key = r['key']
    path = folder/'clips'/(key+'.mp4')
    assert sha256(path.read_bytes()).hexdigest()==r['sha256']
    filename = 'clips/'+path.name
    shutil.copyfile(path,OUT/filename)
    z = load_track(folder/(key+'.npz'))
    start = r['start']
    s = packet(z,start+10.)
    seq = chronology(s,predict(s))
    compact = []
    for q in seq:
        time = q['at']
        data = {}
        for h in ['1','2','4']:
            a,b = q['future'][h],q['simulador'][h]
            data[h] = [a['change'][0],a['half90'][0],*b['points'],*b['crossing']]
        truth = 100.*(1.-float(curve(time-start,r))) if r['group']!='control' else 0.
        ix = np.searchsorted(z['at'],time+1.e-7,side='right')-1
        assert ix>=0
        valid = z['support'][ix]>=.4 and z['spread'][ix]<1.25 and time-z['at'][ix]<.26
        coords = grid(z['m'],z['delta'][ix]).round(3).tolist() if valid else []
        compact.append(dict(t=time,y=q['observed'][0],state=q['state'],truth=truth,f=data,xy=coords))
    assert all(abs(a['t']+.5-b['t'])<1.e-6 for a,b in zip(compact,compact[1:]))
    assert len(seq)>8 and compact[0]['t']<=start+6.
    decisions = {}
    for k in ('46','47'):
        e = r['cuts']['10'][k]
        a = isolated(e,r)
        decisions[k] = dict(t=e['at'],t90=e['t90'],fp=a['fp'],early=a['early']) if e else None
    return dict(src=filename,title=label,id=hand,fps=r['fps'],initial=compact[0]['t'],start=start,
                truth=r['T'],decisions=decisions,seq=compact,glove=r['glove'],fingers=r['n'])

def build():
    torch.set_num_threads(1)
    (OUT/'clips').mkdir(parents=True,exist_ok=True)
    data = [sample(*c) for c in CASES]
    html = Path(__file__).with_name('panel47.html').read_text()
    (OUT/'Explorar.html').write_text(html.replace('/*DATOS*/null',json.dumps(data,separators=(',',':'),allow_nan=False)))

if __name__=='__main__':
    build()

"""Construir un visor local con ejemplos contrastantes seleccionados de los exámenes."""
from hashlib import sha256
from pathlib import Path
import json,shutil
import torch
from banco47 import ROOT,OUT,curve
from banco45 import load_track
from auditar47 import read_trace,agreement
from seguimiento47 import chronology,packet,predict

CASES = [('examen',1471133,'retoma',24.5,'01  ·  Pausa y reanudación'),
         ('examen',1471133,'parcial',24.5,'02  ·  Misma mano, sin reanudación'),
         ('examen',1471132,'normal',16.,'03  ·  Operador con guante'),
         ('reflejo',1472029,'retoma',8.,'04  ·  Cierre prematuro'),
         ('reflejo',1472029,'parcial',8.,'05  ·  Detención con reflejo')]

def sample(bank,hand,kind,at,label):
    folder = ROOT/bank
    r = next(v for v in json.loads((folder/'resultados.json').read_text()) if
              v['seed']==hand and v['group']==kind)
    key = r['key']
    path = folder/'clips'/(key+'.mp4')
    assert sha256(path.read_bytes()).hexdigest()==r['sha256']
    filename = 'clips/'+path.name
    shutil.copyfile(path,OUT/filename)
    s = packet(load_track(folder/'estable'/(key+'.npz')),39.94)
    seq = chronology(s,predict(s))
    assert agreement([{k:v for k,v in q.items() if k!='simulador'} for q in seq],read_trace(folder,key))
    compact = []
    for q in seq:
        time = q['at']
        data = {}
        for h in ['1','2','4']:
            a,b = q['future'][h],q['simulador'][h]
            data[h] = [a['change'][0],a['half90'][0],*b['points'],*b['crossing']]
        truth = 100.*(1.-float(curve(time-r['start'],r)))
        compact.append(dict(t=time,y=q['observed'][0],state=q['state'],truth=truth,f=data))
    assert all(abs(a['t']+.5-b['t'])<1.e-6 for a,b in zip(compact,compact[1:]))
    decisions = {}
    for k in ('46','47'):
        a = r['predictions'][k]
        e = a['value']
        decisions[k] = dict(t=e['at'],t90=e['t90'],fp=a['fp'],early=a['early']) if e else None
    return dict(src=filename,title=label,id=hand,fps=r['fps'],initial=at,start=r['start'],truth=r['T'],
                decisions=decisions,seq=compact)

def build():
    torch.set_num_threads(1)
    (OUT/'clips').mkdir(parents=True,exist_ok=True)
    data = [sample(*c) for c in CASES]
    html = Path(__file__).with_name('panel47.html').read_text()
    (OUT/'Explorar.html').write_text(html.replace('/*DATOS*/null',json.dumps(data,separators=(',',':'),allow_nan=False)))

if __name__=='__main__':
    build()

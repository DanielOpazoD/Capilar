"""Regresiones sobre las salidas ya selladas y el experimento humano."""
import json
import subprocess
from hashlib import sha256
import numpy as np
from banco46 import ROOT,OUT,SERIES,curve
from futuro46 import FUTURE,SEEDS
from examen46 import seal
from laboratorio46 import audit,theoretical
from observador46 import order,SOURCE
from anclas46 import SOURCE as DIAG
from preparar46 import read
from analizar46 import process
from politica46 import prospective
from neurona46 import infer
from trayectoria46 import paths
from optica46 import signal

def validate():
    seal()
    hands = [set(s) for s in (*SERIES.values(),SOURCE,DIAG,SEEDS)]
    assert sum(map(len,hands))==len(set.union(*hands))
    assert audit()==json.loads((ROOT/'total.json').read_text())['audit']
    assert all(d['hits']==d['n'] for d in theoretical() if d['noise']==0.)
    samples = json.loads((ROOT/'observador.json').read_text())
    ids = order(samples)
    assert len(samples)==len(set(ids))==30 and len(ids)==36
    assert min(max(i for i,b in enumerate(ids) if b==a)-ids.index(a)
               for a in set(ids) if ids.count(a)==2)>=12
    for s in samples:
        p = OUT/'estimulos'/(s['id']+'.mp4')
        assert sha256(p.read_bytes()).hexdigest()==s['sha256']
        count = int(subprocess.check_output(['ffprobe','-v','error','-select_streams','v:0',
             '-show_entries','stream=nb_frames','-of','csv=p=0',str(p)]))
        assert count==len(s['values'])
        values = np.array([x for x in s['values'] if x is not None])
        assert s['group']=='control' or (values.min()>=0 and values.max()<=100. and
                                       np.all(np.diff(values)>-1.e-6))
    print('36 observaciones, 30 secuencias y tablas alineadas')
    for name in SERIES:
        folder = ROOT/name
        items = json.loads((folder/'lecturas.json').read_text())
        for r in items:
            pred = r['predictions']
            p,q = pred['45E'],pred['46']
            assert all(p[k]==q[k] for k in ('ok','early','fp','late'))
            if p['value']:
                assert p['value']['at']==q['value']['at']
            if r['T']:
                assert abs(curve(r['T'],r)-.1)<1.e-6 and curve(r['T']-.01,r)>.10
        # Alterar el color de reposo de 12 manos. Comprobar por separado los canales
        # de cronometraje, aun si el veto termina bloqueando esa propuesta.
        for r in items[::max(1,len(items)//12)]:
            old,views,z = read(folder,r['key'])
            nn = infer(paths(signal(z),range(7,40)))
            _,full = process(old,views,z,39.)
            if z:
                z = dict(z,rest=np.flip(z['rest'],0).copy())
            _,alt = process(old,views,z,39.)
            assert full['first']==alt['first'] and full['steps']==alt['steps']
            assert full['first']==prospective(nn,z['m'] if z else None)
    assert len(json.loads((FUTURE/'detalles.json').read_text()))==192
    print('OK integridad de videos, emisión, causalidad y aislamiento del pronóstico')

if __name__=='__main__':
    validate()

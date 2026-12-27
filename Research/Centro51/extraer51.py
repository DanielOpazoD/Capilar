"""Observaciones siempre acotadas por la fecha de primera decisión."""
import json,sys
import numpy as np
from banco45 import load_track
from banco51 import ROOT
from preparar51 import run,files
from curvas51 import observe,deadline,checkpoint

def packet(folder,r,training):
    path,meta = files(folder,r)
    z = load_track(meta)
    e,h = json.loads((ROOT/'previa'/(r['key']+'.json')).read_text())
    end = deadline(z,e)
    d = dict(reason='sin fecha')
    if end is not None:
        p,d['reason'] = observe(path,z,end)
        if p:
            d.update(p)
    # Para entrenar el segundo reloj se aprovechan también los prefijos largos
    # de manos de curso. Nunca pasan al ajuste de las respuestas tempranas.
    full = checkpoint(z)
    if training and full is not None and full!=end:
        q,_ = observe(path,z,full)
        if q:
            d.update({'full_'+k:q[k] for k in ('x','g','has','series','at','onset')})
    return d

def job(args):
    folder,r = args
    dest = ROOT/'medidas'/(r['key']+'.npz')
    if dest.exists():
        return
    training = folder.name not in ('piloto','examen') or folder.parent!=ROOT
    d = packet(folder,r,training)
    with dest.with_suffix('.part').open('wb') as f:
        np.savez(f,**d)
    dest.with_suffix('.part').replace(dest)

if __name__=='__main__':
    (ROOT/'medidas').mkdir(parents=True,exist_ok=True)
    run(job,sys.argv[1:])

"""Certificar decisiones sobre ventanas físicas. No se permite corregir una cifra ya emitida."""
from pathlib import Path
import os,json,sys,tempfile
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from verificar51 import same
from referencia36 import cut
from preparar51 import pool_init,files
from candidato52 import run,decide,estimate
from banco52 import BANK,ROOT,save

def equivalent(a,b):
    return same(a,b) and (not a or a.get('via52')==b.get('via52'))

def check(pair):
    folder,r = pair
    e = r['predictions']['52']['value']
    info = r['diag']
    key = r['key']
    packet = r['reader']
    proof = dict(closed=False,postponed=False)
    if packet['calls']:
        # La presencia del segundo prefijo nunca puede determinar si se espera.
        short,initial = decide(dict(packet,calls=packet['calls'][:1]))
        assert info['wait']==initial['wait'] and info['first']==initial['first'],key
        if info['wait']:
            assert not short
        else:
            assert short==e
        for p in packet['calls']:
            assert estimate(p,3.)==estimate(dict(p,p=0.,veto=0.,v0=0.,p0=0.,has=False),3.)
    if not e and not info['wait']:
        return proof
    path,_ = files(folder,r)
    with tempfile.TemporaryDirectory() as tmp:
        def repeat(at,name):
            q = Path(tmp)/(name+'.mp4')
            cut(path,q,int(np.floor(at*r['fps']+1.e-6))+1)
            return run(q)
        if info['wait']:
            q,w = repeat(info['start'],'antes')
            assert q is None and w['wait']==info['wait'] and w['first']==info['first'],(key,w,info,q)
            proof['postponed'] = True
        if e:
            assert e['instant']<=e['at']+1.e-7 and 0.<e['t90']<=e['at']-e['onset']+1.e-7<=10.+2.e-7,key
            assert e['at']<=r['start']+10.+1.e-7,key
            q,w = repeat(e['at'],'final')
            assert equivalent(e,q) and info['route']==w['route'] and info.get('mix')==w.get('mix'),(key,e,q,info,w)
            proof['closed'] = True
        q,w = run(path)
        assert equivalent(e,q) and w['wait']==info['wait'] and w['route']==info['route'],(key,e,q,info,w)
    return proof

def pilot():
    name = 'piloto'
    a = json.loads((ROOT/('resultados-'+name+'.json')).read_text())
    with ProcessPoolExecutor(int(os.getenv('NCPU','5')),initializer=pool_init) as pool:
        data = list(pool.map(check,[(BANK[name][0],r) for r in a]))
    save(ROOT/'cierres-piloto.json',data)
    print('reproducidos',sum(r['closed'] for r in data),sum(r['postponed'] for r in data))

if __name__=='__main__':
    pilot()

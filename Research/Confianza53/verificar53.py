"""Comparar la lectura completa, el prefijo lógico y el recorte físico a cada decisión."""
import json,os,tempfile,sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import numpy as np
from banco53 import ROOT,BANK,save
from preparar51 import pool_init,files
from candidato53 import run,decide,clock
from verificar52 import equivalent as older
from referencia36 import cut

def equivalent(a,b):
    return older(a,b) and (not a or a.get('via53')==b.get('via53'))

def trace(d):
    return [(s['index'],s['action'],s['reason'],s['expert']) for s in d['trail']]

def check(task):
    folder,r = task
    m,e,d = r['reader'],r['predictions']['53']['value'],r['diag']
    key = r['key']
    proof = dict(closed=False,waits=0,postponed=False)
    separate = []
    for k,(p,u) in enumerate(zip(m['calls'],m['trust'],strict=True)):
        assert clock(p,u)==clock(dict(p,p=0.,veto=0.,v0=0.,p0=0.,has=False),dict(u,accept=0.))
        # Una propuesta heredada fechada después de la visita queda fuera de este
        # prefijo. Reconstruirlo del MP4, sin introducir en él la propuesta futura.
        if d['route']=='51' and e and p['at']<e['at']-1.e-7:
            separate.append(p['at'])
            continue
        shortened = dict(m,calls=m['calls'][:k+1],trust=m['trust'][:k+1],ix=m['ix'][:k+1])
        v,a = decide(shortened)
        assert a['wait']==d['wait'] and trace(a)==trace(d)[:k+1],(key,k,trace(a),trace(d))
        assert equivalent(v,e if e and e['at']<=p['at']+1.e-7 else None),(key,k,v,e)
    if not e and not d['wait']:
        return proof
    path,_ = files(folder,r)
    with tempfile.TemporaryDirectory() as tmp:
        def replay(at,ix):
            dest = Path(tmp)/f'corte-{ix}.mp4'
            cut(path,dest,int(np.floor(at*r['fps']+1.e-6))+1)
            return run(dest)
        for idx,at in enumerate(separate):
            q,_ = replay(at,'previo'+str(idx))
            assert not q,(key,q,e)
        proof['separate'] = len(separate)
        for j,step in enumerate(d['trail']):
            if step['action']!='esperar':
                continue
            q,a = replay(step['at'],j)
            assert not q and a['wait']==d['wait'] and trace(a)==trace(d)[:j+1],(key,j,q,trace(a),trace(d))
            proof.update(postponed=True,waits=proof['waits']+1)
        if e:
            assert e['instant']<=e['at']+1.e-7 and 0.<e['t90']<=e['at']-e['onset']+1.e-7<=10.+2.e-7,key
            assert e['at']<=r['start']+10.+1.e-7,key
            q,a = replay(e['at'],'cierre')
            assert equivalent(e,q) and trace(a)==trace(d) and a['route']==d['route'],(key,e,q,trace(a),trace(d))
            proof['closed'] = True
        q,a = run(path)
        assert equivalent(e,q) and trace(a)==trace(d) and a['route']==d['route'],(key,e,q,trace(a),trace(d))
    return proof

def pilot():
    items = json.loads((ROOT/'resultados-piloto.json').read_text())
    with ProcessPoolExecutor(int(os.getenv('NCPU','5')),initializer=pool_init) as pool:
        proof = list(pool.map(check,[(BANK['piloto'][0],r) for r in items]))
    save(ROOT/'cierres-piloto.json',proof)
    print('verificadas',sum(p['closed'] for p in proof),sum(p['waits'] for p in proof))

if __name__=='__main__':
    pilot()

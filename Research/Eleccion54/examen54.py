"""Evaluación por video. La inferencia recibe únicamente las observaciones de cada prefijo."""
from concurrent.futures import ProcessPoolExecutor
from hashlib import sha256
import os,sys,json,time
import numpy as np
from banco45 import load_track
from examenB45 import isolated
from preparar54 import read,signal,files,pool_init,tag
from banco54 import HERE,ROOT,BANK,EXAMS,verify,save
from resumen49 import overview,compare
from candidato53 import decide as prior
from candidato54 import assign,decide
from campo54 import zones

ARMS = ('53','reloj','54')

def sealed():
    verify()
    previous = tag()
    code = HERE/'codigo.sha256'
    for base,name in [(HERE,code)]+[(ROOT,HERE/(k+'.sha256')) for k in ('red','pares','huella','contraste')]:
        for line in name.read_text().splitlines():
            h,file = line.split()
            if sha256((base/file).read_bytes()).hexdigest()!=h:
                raise ValueError('Se modificó '+file)
    return sha256(code.read_bytes()+previous.encode()).hexdigest()

def evaluate(r):
    m = r['reader']
    old,b = prior(m)
    same,c = decide(m,False)
    full,d = decide(m,True)
    assert bool(old)==bool(same)
    if old:
        assert old['at']==same['at'] and same==full and c==d
    assert b['wait']==d['wait']
    pred = {k:isolated(e,r) for k,e in zip(ARMS,[old,same,full],strict=True)}
    return dict(r,predictions=pred,diag=d,before=b)

def one(job):
    folder,r = job
    m = r['reader']
    video,path = files(folder,r)
    assert sha256(video.read_bytes()).hexdigest()==r['sha256']
    if not m['calls']:
        return None
    n = len(m['calls'])
    z = load_track(path)
    assert abs(z['m']['onset']-m['m']['onset'])<.0001
    return signal(r)[:n],np.stack([zones(z,p['at']) for p in m['calls']])

def score(k,items,pool):
    folder = BANK[k][0]
    for start in range(0,len(items),144):
        block = items[start:start+144]
        data = list(pool.map(one,[(folder,r) for r in block],chunksize=4))
        seq = [r['reader'] for r in block if r['reader']['calls']]
        if seq:
            a,b = zip(*(v for v in data if v))
            assign(seq,np.concatenate(a),np.concatenate(b))
    return [evaluate(r) for r in items]

def report(k,rows):
    print(k,len(rows),flush=True)
    for name,v in overview(rows,ARMS).items():
        print(name,{j:v[j] for j in ['yes','ok','hits','mae','fp','early']},
               'nuevos',sum(r['predictions'][name]['fp'] and not r['predictions']['53']['fp'] for r in rows),flush=True)
    print(compare(rows,'54','53'),flush=True)

def results(k,seal):
    packet = json.loads((ROOT/f'resultados-{k}.json').read_text())
    assert packet['seal']==seal
    return packet['rows']

def main(keys):
    pool_init()
    seal = 'piloto' if keys==['piloto'] else sealed()
    h = tag()
    with ProcessPoolExecutor(int(os.getenv('NCPU','4')),initializer=pool_init) as pool:
        for k in keys:
            assert (seal=='piloto' and k=='piloto') or k in EXAMS
            items = read(k,h)
            rows = score(k,items,pool)
            assert len(rows)==len(BANK[k][1])*dict(examen=12,piloto=12,desafio=5).get(k,4)
            if k!='piloto':
                assert seal==sealed()
            save(ROOT/f'resultados-{k}.json',dict(seal=seal,rows=rows))
            report(k,rows)

if __name__=='__main__':
    main(sys.argv[1:] or EXAMS)

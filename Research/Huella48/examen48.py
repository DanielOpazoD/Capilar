"""Aplicar los motores ya fijados. Ninguna etiqueta entra en apply ni en describe."""
from concurrent.futures import ProcessPoolExecutor
from hashlib import sha256
import json,os,time,sys
import numpy as np
import torch
from banco48 import ROOT,HERE,LEARN,DEV,EXAM,records
from banco45 import load_track
from banco47 import save
from examenB45 import isolated
from espacial44 import identity
from motor48 import apply,weights,describe,adjusted
from frentes48 import BANK
from apoyo48 import TRAIN
from suave48 import STRESS
from contraste48 import CHALLENGE

SETS = {'principal':EXAM,'espacio':(BANK['espacio'],),'suave':(STRESS,),'contraste':(CHALLENGE,)}
ARMS = ('47','ajuste','global','48','igualado')

def sealed():
    for row in (HERE/'codigo.sha256').read_text().splitlines():
        digest,name = row.split()
        assert sha256((HERE/name).read_bytes()).hexdigest()==digest,name
    hands = [n for _,rng in LEARN+DEV+(TRAIN,BANK['curso'])+sum(SETS.values(),()) for n in rng]
    assert len(hands)==len(set(hands))==1848
    weights()

def predictions(z,old):
    d = describe(z)
    event,diag = apply(old,z,d,weights())
    base,_ = apply(old,z,d,weights(),'global')
    eq = event
    if d and d['has']:
        ix = np.flatnonzero(z['at']<=d['at']+1.e-7)[-8:]
        new = dict(z,rest=np.median(z['rgb'][ix],axis=0))
        check = describe(new)
        # Un reposo ficticio puede modificar el veto. Nunca mueve el tiempo.
        assert all(np.array_equal(d[k],check[k]) for k in ('base','spatial','detail','orientation'))
        eq,_ = apply(old,new,check,weights())
        if eq and event and eq['branch']==event['branch']:
            assert abs(eq['t90']-event['t90'])<1.e-7
        diag['intervencion'] = True
    return {'47':old,'ajuste':adjusted(old),'global':base,'48':event,'igualado':eq},diag

def job(item):
    torch.set_num_threads(1)
    folder,r = item
    k = r['key']
    movie = folder/'clips'/(k+'.mp4')
    assert sha256(movie.read_bytes()).hexdigest()==r['sha256']
    z = load_track(folder/(k+'.npz'))
    old = r['cuts']['10']['47']
    events,diag = predictions(z,old)
    pr = {arm:isolated(e,r) for arm,e in events.items()}
    site = identity(r,events['48']) if events['48'] else None
    early = None
    if '8' in r['cuts']:
        old8 = r['cuts']['8']['47']
        early = {a:isolated(e,r) for a,e in [('47',old8),('48',adjusted(old8))]}
        # Si una retirada errónea adelantara la revisión, repetir el prefijo exacto.
        if z and z['m']['onset']+9.8<=r['start']+8.+1.e-7:
            from analizar48 import run,decode,initial_frame
            t,im,raw = decode(movie)
            n = len(t)-2*r['fps']
            early['48'] = isolated(run(t[:n],im[:n],raw[:n],initial_frame(movie))[0],r)
    return dict(r,predictions=pr,diagnostico=diag,site=site,eight=early,source=folder.name)

def run(name):
    jobs = list(records(SETS[name]))
    start = time.monotonic()
    with ProcessPoolExecutor(int(os.getenv('NCPU','6'))) as pool:
        rows = list(pool.map(job,jobs,chunksize=10))
    assert len(set(r['sha256'] for r in rows))==len(rows)
    save(ROOT/(name+'-resultado.json'),rows)
    print(name,len(rows),round(time.monotonic()-start,1),flush=True)

def read(name):
    return json.loads((ROOT/(name+'-resultado.json')).read_text())

if __name__=='__main__':
    sealed()
    for name in sys.argv[1:] or SETS:
        run(name)

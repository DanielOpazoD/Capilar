"""Prueba técnica independiente tras corregir la prioridad de una emisión ya realizada."""
import os,json,time
from concurrent.futures import ProcessPoolExecutor
from unittest.mock import patch
from hashlib import sha256
from pathlib import Path
from banco53 import ROOT,HERE,BANK,records,old,original,save,verify
from examen53 import pool_init,source,assemble,estimate,files,attach,evaluate,load_track
from corregir53 import tag
from orden53 import chronological,run,conflict
from resumen53 import overview,compare,DATA,pretty,TWO
import verificar53

FOLDER = ROOT/'replica'
HANDS = range(1545001,1545037)

def series(name,seed):
    for q in original(name,seed):
        fps = q['fps']
        # El control entre 9,8 y 10 s quedará justo antes de un segundo entero.
        start = int(q['start'])+max(1,round(.1*fps))/fps
        yield dict(q,start=start)

def process(pair):
    seed,h = pair
    dest = FOLDER/'prueba'/f'{seed}.json'
    if dest.exists():
        assert json.loads(dest.read_text())['seal']==h
        return
    name = 'replica'
    with patch.dict(old.BANK,replica=(FOLDER,HANDS)),patch.object(old,'series',series):
        old.work((name,seed))
    rows = [r for _,r in records(((FOLDER,[seed]),))]
    for r in rows:
        source((name,FOLDER,r))
    items,b = assemble(rows)
    estimate([r['reader'] for r in items],b)
    scored = []
    for r in items:
        m = r['reader']
        path,z = files(FOLDER,r)
        if m['calls']:
            attach(m,b,path,load_track(z))
        orig = evaluate(r)
        fixed = chronological(path,m)
        rec = evaluate(dict(r,reader=fixed))
        rec['predictions']['52'] = orig['predictions']['52']
        rec['predictions']['sin_orden'] = orig['predictions']['53']
        rec.update(conflict=conflict(m),earlier=fixed is not m)
        with patch.object(verificar53,'run',run):
            rec['proof'] = verificar53.check((FOLDER,rec))
        scored.append(rec)
    save(dest,dict(seal=h,rows=scored))

def main():
    with patch.dict(BANK,replica=(FOLDER,HANDS)):
        verify()
    h = sha256(tag().encode()+Path(__file__).read_bytes()).hexdigest()
    for k in ('prueba','clips'):
        (FOLDER/k).mkdir(exist_ok=True,parents=True)
    start = time.monotonic()
    with ProcessPoolExecutor(int(os.getenv('NCPU','9')),initializer=pool_init) as pool:
        for i,_ in enumerate(pool.map(process,[(s,h) for s in HANDS]),1):
            print(i,round(time.monotonic()-start,1),flush=True)
    data = [r for s in HANDS for r in json.loads((FOLDER/'prueba'/f'{s}.json').read_text())['rows']]
    assert len(data)==432 and sum(bool(r['T']) for r in data)==288
    d = dict(seal=h,hands=len(HANDS),conflicts=sum(r['conflict'] for r in data),
        protected=sum(r['earlier'] for r in data),closed=sum(r['proof']['closed'] for r in data),
        waits=sum(r['proof']['waits'] for r in data),summary=overview(data,('52','sin_orden','53')),
        delta=compare(data,'53','52'))
    DATA.mkdir(exist_ok=True)
    pretty(DATA/'Replica.json',d)
    print(d)

if __name__=='__main__':
    main()

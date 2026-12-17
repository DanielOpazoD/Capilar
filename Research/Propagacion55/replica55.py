"""Nuevo banco posterior al análisis de la ablación. Inferencia inalterada."""
from hashlib import sha256
import json,os,time
from concurrent.futures import ProcessPoolExecutor
from unittest.mock import patch
from banco55 import BANK,ROOT,HERE,SPLIT,save,compute,tag,pool_init,verify,files
from examen55 import sealed,evaluate,isolated
from previa55 import video,obtain,tag as installed,setup
from muestras55 import populate,NAMES
from calibrar55 import apply
from candidato55 import first,TIME,decide
from verificar55 import check
from resumen55 import summary,compare,overview,dump

IDS = range(1566001,1566097)
FOLDER = ROOT/'replica'
NAME = 'examen'
def boot():
    setup()
    BANK[NAME] = (FOLDER,IDS)
    SPLIT[NAME] = (IDS.start,len(IDS),12)

def stamp():
    with patch.dict(BANK,replica=(FOLDER,IDS)):
        verify()
    return sha256(sealed().encode()+(HERE/'Replica.md').read_bytes()+(HERE/'replica55.py').read_bytes()).hexdigest()

def main():
    pool_init()
    h = stamp()
    (FOLDER/'clips').mkdir(exist_ok=True,parents=True)
    (ROOT/'pruebas').mkdir(exist_ok=True)
    key = FOLDER/'sello'
    if not key.exists():
        key.write_text(h)
    assert key.read_text()==h
    start = time.monotonic()
    tasks = [(NAME,i,tag()) for i in IDS]
    with ProcessPoolExecutor(int(os.getenv('NCPU','12')),initializer=boot) as pool:
        for i,_ in enumerate(pool.map(compute,tasks),1):
            if i%8==0:
                print(i,round(time.monotonic()-start,1),flush=True)
        with patch.dict(BANK,replica=(FOLDER,IDS)),patch.dict(SPLIT,replica=(IDS.start,len(IDS),12)):
            video('replica',pool,installed())
            rows = obtain('replica')
            assert len(rows)==len(IDS)*12
            populate(rows,'replica',pool)
            apply([r['reader'] for r in rows],NAMES)
            out = []
            for r in rows:
                m = r['reader']
                e,d = decide(first(files(FOLDER,r)[0],m,TIME),True,TIME)
                a = evaluate('replica',r)
                a['predictions']['sin'] = isolated(e,r)
                out.append(a)
            save(ROOT/'resultados-replica.json',dict(rows=out,seal=h))
            print(overview(out,('54','55','sin')),flush=True)
            proof = list(pool.map(check,[(NAME,r,h) for r in out]))
    assert stamp()==h
    assert all(q['closed']==bool(r['predictions']['55']['value']) for r,q in zip(out,proof,strict=True))
    stats = summary(out)
    stats['temporal_extra'] = overview(out,('sin',))['sin']
    stats['temporal_vs_54'] = compare(out,'sin','54')
    stats['espacial_vs_temporal'] = compare(out,'55','sin')
    stats['sello'] = h
    stats['pruebas'] = {k:sum(int(v.get(k,0)) for v in proof) for k in ['closed','waits','separate','repeat']}
    dump('Replica.json',stats)
    print(stats['comparacion'],stats['pruebas'],flush=True)

if __name__=='__main__':
    main()

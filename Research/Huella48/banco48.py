"""Examen con la distribución corta anterior, manos nuevas y MP4 sin cuadros de relleno."""
from concurrent.futures import ProcessPoolExecutor
from hashlib import sha256
from pathlib import Path
from unittest.mock import patch
import os,time,json
import mapa47 as factor
import plazo47 as pause
from banco47 import save,ROOT as PRIOR
from examen47 import check

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]/'build/r48'
OUT = HERE.parents[2]/'outputs/Capilar-48'
LEARN = ((PRIOR/'mapa',factor.HANDS),(PRIOR/'plazo',pause.SEEDS))
from replica_corta47 import SETS
DEV = tuple(SETS)
EXAM = ((ROOT/'factor',range(1481001,1481097)),(ROOT/'pausa',range(1482001,1482145)))

def records(groups):
    for folder,ids in groups:
        for seed in ids:
            for v in json.loads((folder/f'{seed}.json').read_text()):
                assert seed==v['seed']
                yield folder,v

def job(pair):
    j,seed = pair
    folder,ids = EXAM[j]
    if j==0:
        with patch.multiple(factor,MAP=folder,HANDS=ids):
            factor.run(seed)
    else:
        with patch.multiple(pause,WINDOW=folder,SEEDS=ids):
            pause.work(seed)

def prepare():
    check()
    hands = [n for _,ids in LEARN+DEV+EXAM for n in ids]
    assert len(set(hands))==len(hands)==720
    jobs = []
    for j,(folder,ids) in enumerate(EXAM):
        (folder/'clips').mkdir(parents=True,exist_ok=True)
        stamp = folder/'huella'
        digest = sha256(b''.join(p.read_bytes() for p in (Path(__file__),Path(factor.__file__),Path(pause.__file__)))).hexdigest()
        if not stamp.exists():
            stamp.write_text(digest)
        assert stamp.read_text()==digest
        jobs.extend((j,seed) for seed in ids)
    start = time.monotonic()
    with ProcessPoolExecutor(int(os.getenv('NCPU','10'))) as pool:
        for n,_ in enumerate(pool.map(job,jobs),1):
            if n%20==0:
                print(n,round(time.monotonic()-start,1),flush=True)
    hashes = set()
    for folder,r in records(EXAM):
        path = folder/'clips'/(r['key']+'.mp4')
        assert sha256(path.read_bytes()).hexdigest()==r['sha256']
        hashes.add(r['sha256'])
    assert len(hashes)==960

if __name__=='__main__':
    prepare()

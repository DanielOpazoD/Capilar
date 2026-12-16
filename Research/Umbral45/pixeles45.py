"""Prueba de identidad desde los MP4 y punto exacto de separación de cada pareja."""
from concurrent.futures import ProcessPoolExecutor
from hashlib import sha256
import os
import time
import json
import torch
from comprobar40 import frame_scan
from banco45 import ROOT,BANK,save


def pairs(rows):
    for k in ('parcial','frontera'):
        yield rows['normal'],rows[k],rows[k]['split']
    if 'retoma' in rows:
        yield rows['retoma'],rows['parcial'],rows['retoma']['resume']


def audit(item):
    torch.set_num_threads(1)
    name,seed = item
    base = ROOT/name
    meta = base/'manos'/f'{seed}.json'
    start = time.monotonic()
    while not meta.exists():
        if time.monotonic()-start>1800:
            raise TimeoutError(seed)
        time.sleep(3.)
    rows = {r['group']:r for r in json.loads(meta.read_text())}
    def path(r):
        return base/'clips'/(r['key']+'.mp4')
    for r in rows.values():
        assert sha256(path(r).read_bytes()).hexdigest()==r['sha256']
    result = []
    for a,b,step in pairs(rows):
        end = a['start']+step
        assert a['fps']==b['fps'] and a['target']==b['target'] and a['start']==b['start']
        n = frame_scan([path(a),path(b)],end,a['fps'])
        result.append(dict(seed=seed,a=a['key'],b=b['key'],end=end,frames=n))
    return result


if __name__=='__main__':
    with ProcessPoolExecutor(int(os.getenv('NCPU','3'))) as pool:
        for name in BANK:
            tests = sum(pool.map(audit,((name,s) for s in BANK[name])),[])
            print(name,len(tests),sum(s['frames'] for s in tests),flush=True)
            save(ROOT/name/'pixeles.json',tests)

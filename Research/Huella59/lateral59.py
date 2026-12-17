"""Mantener fijo el operador y desplazar la huella subyacente, con y sin luz."""
from concurrent.futures import ProcessPoolExecutor
from unittest.mock import patch
from hashlib import sha256
from pathlib import Path
import os,time
import numpy as np
from banco59 import ROOT,BANK,pool_init,save
import banco51 as scene

FOLDER = ROOT/'lateral'
HANDS = range(1608001,1608049)
def generate(seed):
    dest = FOLDER/f'{seed}.json'
    if dest.exists():
        return
    with patch.dict(scene.BANK,prueba=(FOLDER,HANDS)):
        template = list(scene.series('prueba',seed))
    a = template[3]
    center = scene.geometry(a,0.)[0]
    offsets = [-3.35,0.,3.35]
    items = []
    for slot in range(8):
        lit = slot in (3,4,5,7)
        r = a if slot<6 else template[10]
        dx = offsets[slot%3] if slot<6 else 0.
        q = dict(r,slot=slot,spec=lit,shift=dx,sweep=a['sweep'] if lit else 0.,
                 key=sha256(f'huella59/{seed}/{slot}'.encode()).hexdigest()[:24])
        hand,field,spot,axis = scene.geometry(q,dx)
        hand.off = center.off.copy()
        assert np.array_equal(hand.rest,center.rest) and field.max()>.70
        proxy = scene.CameraMotion(q)
        with patch.object(scene.cam,'cv',proxy):
            rec = hand.render(dict(q,spot_xy=spot.tolist(),axis_xy=axis.tolist()),FOLDER/'clips')
        path = FOLDER/'clips'/(q['key']+'.mp4')
        t,im,raw = scene.decode(path)
        assert abs(t[-1]-r['start']-10.)<1.e-5
        z = scene.read(t,im,raw,scene.initial_frame(path))
        scene.save_track(FOLDER/(q['key']+'.npz'),z)
        items.append(rec)
    assert len({r['T'] for r in items[:6]})==1 and not any(r['T'] for r in items[6:])
    save(dest,items)

def main():
    assert min(HANDS)>max(s for _,span in BANK.values() for s in span)
    (FOLDER/'clips').mkdir(exist_ok=True,parents=True)
    stamp = FOLDER/'sello'
    value = sha256(Path(__file__).read_bytes()).hexdigest()
    if not stamp.exists():
        stamp.write_text(value)
    assert stamp.read_text()==value
    now = time.monotonic()
    with ProcessPoolExecutor(int(os.getenv('NCPU','4')),initializer=pool_init) as pool:
        for j,_ in enumerate(pool.map(generate,HANDS),1):
            if j%4==0:
                print(j,round(time.monotonic()-now,1),flush=True)

if __name__=='__main__':
    main()

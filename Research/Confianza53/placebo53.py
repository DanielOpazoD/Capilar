"""Tras pedir más evidencia, conservar el último cuadro con y sin ruido y un reflejo local."""
import json,tempfile,os,time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import cv2 as cv
import numpy as np
from banco53 import ROOT,BANK,save
from examen53 import ALL,sealed,results
from preparar51 import pool_init,files
from candidato53 import run
from candidato52 import run as old
from integridad52 import changed
from placebo52 import freeze

def disturbed(original,out,r,at):
    cap = cv.VideoCapture(str(original),cv.CAP_FFMPEG,[cv.CAP_PROP_N_THREADS,1])
    writer = None
    rng = np.random.default_rng([r['seed'],53119])
    try:
        while True:
            ok,f = cap.read()
            if not ok:
                break
            t = cap.get(cv.CAP_PROP_POS_MSEC)/1000.-at
            if writer is None:
                h,w = f.shape[:2]
                writer = cv.VideoWriter(str(out),cv.VideoWriter_fourcc(*'FFV1'),float(r['fps']),(w,h))
                assert writer.isOpened()
                y,x = np.mgrid[:h,:w].astype('f')
                cx,cy = np.array(r['reader']['m']['contact'])*w/90.
            if t>1.e-7:
                noise = rng.integers(-2,3,f.shape,dtype=np.int16)
                xx = cx+.065*w*np.sin(t*2.1)
                light = 34.*np.exp(-((x-xx)**2+(y-cy)**2)/(2*(.037*w)**2))
                f = (f+noise+np.rint(light[:,:,None])).clip(0,255).astype('uint8')
            writer.write(f)
    finally:
        cap.release()
        if writer:
            writer.release()

def test(job):
    name,r = job
    first = r['diag']['start']
    v = r['predictions']['53']
    path = files(BANK[name][0],r)[0]
    obs = dict(name=name,key=r['key'],kind=r['variant'],at=first,number=bool(v['value']),hit=v['hit'],
         seen=bool(r['T'] and first>=r['start']+r['T']-1.e-7),wait=r['diag']['wait'])
    with tempfile.TemporaryDirectory() as td:
        flat,shine = [Path(td)/(n+'.avi') for n in ('congelado','brillo')]
        freeze(path,flat,first,r['fps'])
        disturbed(flat,shine,r,first)
        for key,dest in [('flat',flat),('spot',shine)]:
            e,d = run(dest)
            assert d['wait']==obs['wait'] and abs(d['start']-first)<1.e-6
            # Comparación con el lector local de 52, que ya exigía al menos un píxel diferente.
            a,b = old(dest)
            checked = bool(a and (not b['wait'] or changed(dest,b['start'],a['at'])))
            obs[key] = dict(number=bool(e),why=d['why'],old=checked,
                     old_delayed=bool(checked and b['wait']),newfp=bool(e and not checked and not obs['seen']))
    return obs

def main():
    tag = sealed()
    tasks = [(n,r) for n in ALL for r in results(n,tag) if r['diag']['wait']]
    with ProcessPoolExecutor(int(os.getenv('NCPU','6')),initializer=pool_init) as pool:
        data = list(pool.map(test,tasks))
    assert sealed()==tag
    save(ROOT/'placebo.json',data)
    print(len(data),sum(r['number'] for r in data),[(k,sum(r[k]['number'] for r in data)) for k in ('flat','spot')])

if __name__=='__main__':
    main()

"""Falsación posterior al cierre. Sustituir el futuro por copias exactas del último fotograma visto."""
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import os,json,tempfile,time
import numpy as np
import cv2 as cv
from banco52 import BANK,HERE,ROOT,save
from examen52 import EXAMS,sealed,results
from preparar51 import pool_init,files
from candidato52 import run
from integridad52 import changed
from resumen52 import dump

def freeze(src,dst,at,fps):
    cap = cv.VideoCapture(str(src),cv.CAP_FFMPEG,[cv.CAP_PROP_N_THREADS,1])
    assert cap.isOpened()
    writer = None
    frames,stamps = [],[]
    copies = 0
    try:
        while True:
            ok,frame = cap.read()
            if not ok:
                break
            stamps.append(cap.get(cv.CAP_PROP_POS_MSEC)/1000.)
            if writer is None:
                writer = cv.VideoWriter(str(dst),cv.VideoWriter_fourcc(*'FFV1'),float(fps),frame.shape[1::-1])
                assert writer.isOpened()
            if stamps[-1]>at+1.e-7:
                frame = frames[-1]
                copies += 1
            writer.write(frame)
            frames.append(frame)
    finally:
        if writer:
            writer.release()
        cap.release()
    assert copies>0 and abs(stamps[-copies-1]-at)<1.e-6
    check = cv.VideoCapture(str(dst),cv.CAP_FFMPEG,[cv.CAP_PROP_N_THREADS,1])
    try:
        for i,f in enumerate(frames):
            ok,observed = check.read()
            assert ok and np.array_equal(f,observed),(src,i)
            assert abs(check.get(cv.CAP_PROP_POS_MSEC)/1000.-stamps[i])<1.e-6
        assert not check.read()[0]
    finally:
        check.release()
    return copies

def test(job):
    name,r = job
    a,b = [r['predictions'][i] for i in ['51','52']]
    first = a['value']['at']
    path = files(BANK[name][0],r)[0]
    with tempfile.TemporaryDirectory() as td:
        dest = Path(td)/'quieto.avi'
        n = freeze(path,dest,first,r['fps'])
        e,d = run(dest)
        stop = r['diag'].get('second',r['start']+10.)
        assert changed(path,first,stop)
        assert not changed(dest,first,stop)
        if e:
            assert e['at']<=stop+1.e-7 and not changed(dest,first,e['at'])
        if b['value']:
            assert changed(path,first,b['value']['at'])
    assert d['wait']==r['diag']['wait'] and d['first']==r['diag']['first'] and abs(d['start']-first)<1.e-6
    # Sin imágenes de un nuevo cruce, solo hay objetivo temporal comprobable si ya se alcanzó antes.
    available = a['ok']
    return dict(name=name,key=r['key'],kind=r['variant'],copies=n,available=available,
        reason=d['why'],initial=a['hit'],final=b['hit'],real=bool(b['value']),false_real=b['fp'],
        early=a['early'],no_cross=not r['T'],frozen=bool(e),
        hit=bool(e and available and abs(e['t90']-r['T'])<.5),
        real_t90=(b['value'] or {}).get('t90'),frozen_t90=(e or {}).get('t90'))

def summary(rows):
    return dict(n=len(rows),initial_hits=sum(r['initial'] for r in rows),
        real_number=sum(r['real'] for r in rows),real_hits=sum(r['final'] for r in rows),
        frozen_number=sum(r['frozen'] for r in rows),frozen_hits=sum(r['hit'] for r in rows),
        prevented_by_freeze=sum(r['real'] and not r['frozen'] for r in rows),
        added_by_freeze=sum(r['frozen'] and not r['real'] for r in rows))

def main():
    tag = sealed()
    tasks = [(k,r) for k in EXAMS for r in results(k,tag) if r['diag']['wait']]
    with ProcessPoolExecutor(int(os.getenv('NCPU','6')),initializer=pool_init) as pool:
        data = list(pool.map(test,tasks))
    assert sealed()==tag
    save(ROOT/'placebo.json',data)
    out = {}
    for name in EXAMS:
        part = [v for v in data if v['name']==name]
        out[name] = {k:summary([x for x in part if x[k]]) for k in ['available','early','no_cross']}
        out[name]['all'] = summary(part)
    out['launcher'] = dict(original_distinct=len(data),frozen_rejected=len(data),
                    suppressed=sum(r['frozen'] for r in data))
    dump(HERE/'datos'/'placebo.json',out)
    print(out)

if __name__=='__main__':
    main()

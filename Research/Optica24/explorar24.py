"""Material del visor. Las etiquetas se unen después de la predicción."""
import sys
import json
import base64
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor
import numpy as np
import cv2 as cv
from puntuar24 import join
import lector24

cv.setNumThreads(1)


def frame(path,t):
    cap = cv.VideoCapture(str(path),cv.CAP_FFMPEG,[cv.CAP_PROP_N_THREADS,1])
    cap.set(cv.CAP_PROP_POS_MSEC,1000*t)
    ok,bgr = cap.read()
    cap.release()
    if not ok:
        raise ValueError('Cuadro inaccesible')
    ok,b = cv.imencode('.jpg',bgr,[cv.IMWRITE_JPEG_QUALITY,90])
    if not ok:
        raise ValueError('Codificación')
    return 'data:image/jpeg;base64,'+base64.b64encode(b).decode('ascii')


def take(job):
    folder,r = job
    p = r['p']
    with np.load(folder/'cache'/(r['key']+'.npz')) as f:
        detail = lector24.read(dict(f),lector24.MODEL,lector24.ANGULAR,lector24.GATE,detail=True)
    if detail.get('value')!=p.get('value'):
        raise ValueError('El visor no reproduce el estimador')
    cfg = r['cfg']
    return dict(case=r['group'],condition=r['condition'],control=cfg['control'],time=cfg['t90'],
                camera=r['camera'],truth=[cfg[k] for k in ('yaw','pitch','roll')],point=r['center'],
                source=frame(folder/'clips'/(r['key']+'.mp4'),r['onset']+.42),
                **{k:p.get(k) for k in ('angles','center','tip','value','previous','reason','normal','vote')},
                **{k:detail.get(k) for k in ('mapBlood','mapGloss','timeCurve','curve')},
                ts=detail.get('time'))


if __name__=='__main__':
    here = Path(__file__).resolve().parent
    w,o = map(Path,sys.argv[1:3])
    cache = w/'scenes.json'
    if '--reuse' not in sys.argv:
        rows = join(w/'prueba',w/'prueba.jsonl',864)
        with ProcessPoolExecutor(6,initializer=lector24.init,initargs=(w,)) as pool:
            scenes = list(pool.map(take,((w/'prueba',r) for r in rows),chunksize=8))
        cache.write_text(json.dumps(scenes,allow_nan=False))
    payload = dict(scenes=json.loads(cache.read_text()),first=json.loads((here/'resultados.json').read_text()),
                   second=json.loads((here/'confirmacion.json').read_text()))
    html = (here/'visor24.html').read_text().replace('/*DATOS*/',json.dumps(payload,allow_nan=False))
    o.mkdir(exist_ok=True,parents=True)
    (o/'Laboratorio.html').write_text(html)

"""Medir sensibilidad a la codificación sin contar de nuevo las manos del examen."""
from pathlib import Path
import json
import cv2 as cv
import numpy as np
from base49 import HERE,ROOT,OUT,SENSOR,records
from compresion49 import HIGH,SCENES
from examen49 import read
from resumen49 import overview
from resumen47 import compare

def decoded(path):
    c = cv.VideoCapture(str(path))
    frames = []
    while True:
        ok,frame = c.read()
        if not ok:
            break
        frames.append(frame)
    c.release()
    return np.stack(frames)

def identical(rows):
    pair = [r for r in rows if r['seed']==1504028 and r['variant'] in ('reanuda','parcial')]
    assert len(pair)==2
    paths = [ROOT/r['source']/'clips'/(r['key']+'.mp4') for r in pair]
    a,b = map(decoded,paths)
    assert len(a)==len(b)==427
    mask = (a!=b).any((1,2,3))
    return dict(same_bytes=paths[0].read_bytes()==paths[1].read_bytes(),different_frames=int(mask.sum()),
                from_s=float(np.argmax(mask)/pair[0]['fps']-pair[0]['start']) if mask.any() else None,
                output49=[r['predictions']['49']['value'] for r in pair])

def measure(matched):
    b = [dict(r,predictions={'original':r['predictions']['49'],'detalle':q['predictions']['49']}) for r,q in matched]
    return dict(summary=overview(b,('original','detalle')),difference=compare(b,'detalle','original'))

def analyze():
    original = [r for r in read('sensor') if r['variant'] in SCENES]
    improved = [r for _,r in records(((HIGH,SENSOR[1]),))]
    assert len(original)==len(improved)==960
    matched = list(zip(original,improved,strict=True))
    assert all(r['key']==q['key'] and r['T']==q['T'] and r['crf']==q['original_crf'] for r,q in matched)
    proof = json.loads((HIGH/'prueba.json').read_text())
    proof.update(original=identical(original),crf12=identical(improved))
    assert proof['original']['same_bytes'] and proof['original']['different_frames']==0
    assert proof['crf12']['different_frames']==14
    result = dict(proof=proof,total=measure(matched),replayed=sum(bool(r['checked']) for r in improved),
                  by={k:measure([(r,q) for r,q in matched if r['variant']==k]) for k in SCENES},
                  by_crf={str(v):measure([(r,q) for r,q in matched if r['crf']==v]) for v in [18,22,26,28]})
    for folder in (OUT,HERE/'datos'):
        (folder/'Compresion49.json').write_text(json.dumps(result,indent=1,ensure_ascii=False,allow_nan=False)+'\n')
    print(proof['crf12'])
    for k,d in {'total':result['total'],**result['by']}.items():
        print(k,[(v['yes'],v['ok'],v['hits'],v['fp'],v['mae']) for v in d['summary'].values()])
    print(result['total']['difference'])

if __name__=='__main__':
    analyze()

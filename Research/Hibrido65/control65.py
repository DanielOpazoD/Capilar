"""Pruebas de transporte, cronología, integridad de la imagen inicial y diagnósticos agregados."""
import csv,json,hashlib
from concurrent.futures import ThreadPoolExecutor
from collections import Counter
import cv2 as cv
import numpy as np
from bandas64 import save
from datos65 import ROOT,HERE,OUT
from piel65 import ARMS
from banco65 import KINDS

def first(path):
    cap=cv.VideoCapture(str(path),cv.CAP_FFMPEG,[cv.CAP_PROP_N_THREADS,1])
    ok,frame=cap.read()
    cap.release()
    assert ok
    return hashlib.sha256(frame.tobytes()).hexdigest()

def audit(name='prueba65'):
    rows=json.loads((ROOT/(name+'.json')).read_text())
    n=len(set(x['seed'] for x in rows))
    assert len(rows)==n*len(KINDS)*len(ARMS)
    groups={(r['seed'],r['arm'],r['case']):r for r in rows}
    assert len(groups)==len(rows) and len({r['sha'] for r in rows})==len(rows)
    with ThreadPoolExecutor(6) as pool:
        for r,d in zip(rows,pool.map(first,[ROOT/name/'clips'/(r['key']+'.mp4') for r in rows])):r['first']=d
    seeds=sorted(set(r['seed'] for r in rows))
    footprints=[];motions=[];errors=[];noLeak=0
    for s in seeds:
        for k in KINDS:
            arm=[groups[s,a,k] for a in ARMS]
            assert len({x['curve'] for x in arm})==1
            assert len({(x['start'],x['release'],x['T'],x['glove'],x['fps'],x['crf'],x['width']) for x in arm})==1
            assert arm[-2]['before']==arm[-1]['before']
        for a in ARMS:
            series=[groups[s,a,k] for k in KINDS]
            assert len({x['before'] for x in series})==1
            noLeak+=int(len({x['first'] for x in series})==1)
            assert series[0]['T']*2==series[-1]['T']
            assert series[2]['T'] is None and series[3]['T'] is None
            if a=='movil':
                assert len({tuple(x['tau']) for x in series})==1
                assert len({x['maxMotion'] for x in series})==1
                r=series[0]
                errors.append(r['inverseError'])
                motions.append(r['maxMotion'])
                footprints.append((r['atlas'],r['slot']))
    assert len(set(footprints))==n
    def stats(x):return dict(zip(['min','median','p95','max'],np.quantile(x,[0,.5,.95,1]).tolist()))
    result=dict(files=len(rows),hands=n,curves=n*len(KINDS),beforeEqual=n*4,afterEqual=noLeak,
        motions=stats(motions),inverseError=stats(errors),minDet=min(r['jac'] for r in rows),
        overInverse012=sum(x>.12 for x in errors),glove=sum(groups[s,'movil','nulo']['glove'] for s in seeds),
        law=dict(Counter(groups[s,'movil','rapido']['kind'] for s in seeds)),
        fps=dict(Counter(groups[s,'movil','rapido']['fps'] for s in seeds)))
    save(ROOT/f'{name}-control.json',result)
    print(result,flush=True)
    return result

def export():
    OUT.mkdir(parents=True,exist_ok=True)
    r={k:json.loads((ROOT/f'prueba65-{k}.json').read_text()) for k in ('motor','realismo','control')}
    r['gpu']=json.loads((HERE/'Nube.json').read_text())
    with (ROOT/'prueba65-lecturas.csv').open() as f:rows=list(csv.DictReader(f))
    assert len(rows)==1600
    fp=[x for x in rows if x['fp']=='True']
    r['fp']=[{k:x[k] for k in ('seed','case','arm','condition','inherited60','seconds','T')} for x in fp]
    r['fpHands']=len({x['seed'] for x in fp})
    r['perArm']={}
    for a in ARMS:
        v=[x for x in rows if x['arm']==a]
        assert len(v)==400 and sum(x['T']!='' for x in v)==240
        r['perArm'][a]=dict(errorsOnNull=sum(x['case']=='nulo' and x['fp']=='True' for x in v),
             errorsOnStalled=sum(x['case']=='detenido' and x['fp']=='True' for x in v),
             errorsEarly=sum(x['early']=='True' for x in v))
    for folder in (HERE,OUT):save(folder/'Resultados.json',r)
    (OUT/'Lecturas.csv').write_text((ROOT/'prueba65-lecturas.csv').read_text(),encoding='utf-8-sig')
    print('Controles',r['perArm'])
if __name__=='__main__':audit();export()

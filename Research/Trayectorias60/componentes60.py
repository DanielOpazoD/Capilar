"""Ablación posterior del residual por punto. Sin entrenamiento ni cambios de permisos."""
from concurrent.futures import ProcessPoolExecutor
from unittest.mock import patch
import os
import numpy as np
from banco60 import ROOT,HERE,save,files,pool_init
from examen60 import main,results,sealed,isolated
from candidato60 import prev,compute,decide
from resumen49 import compare,overview
import soporte60 as tracking

def contour(clip,prior,radius,ref):
    common,confidence = tracking.geometry(clip,prior,radius,ref)
    delta,q = tracking.independent(clip,prior,radius,ref)
    # Conservar los pesos del seguidor móvil y su detector de calidad,
    # desactivar solo la corrección residual de posición por zona.
    _,quality = tracking.combine(common,confidence,delta,q)
    shift = common.astype('f')
    shift[quality<=.14] = 0.
    return shift,quality

def probe(record):
    k,r = record
    predictions = dict(r['predictions'])
    if r.get('pack'):
        path = files(ROOT/k,r)[0]
        t,im,raw = prev.decode(path)
        z = prev.read(t,im,raw,prev.initial_frame(path))
        args = [r[key] for key in ('reader','obs56','obs57','x','w')]
        with patch.object(tracking,'follow',contour):
            pack = compute(z,(t,im,raw),*args)
        e,_ = decide(*args,pack,'zonas')
        assert e['at']==predictions['59']['value']['at']
        predictions['contorno'] = isolated(e,r)
    else:
        predictions['contorno'] = predictions['59']
    return dict(r,predictions=predictions)

def main_report():
    pool_init()
    h = sealed()
    jobs = [(k,r) for k in main.EXAMS for r in results(ROOT,k,h) if r['predictions']['59']['ok']]
    with ProcessPoolExecutor(int(os.getenv('NCPU','3')),initializer=pool_init) as pool:
        samples = list(pool.map(probe,jobs,chunksize=3))
    def group(rows):
        return dict(n=len(rows),aplicables=sum(bool(r.get('pack')) for r in rows),
          resumen=overview(rows,['59','comun','contorno','zonas']),
          aporte=compare(rows,'zonas','contorno'))
    out = dict(sello=h,total=group(samples),con_reflejo=group([r for r in samples if r['spec']]),
          sin_reflejo=group([r for r in samples if not r['spec']]))
    save(HERE/'datos/Componentes.json',out)
    print([(k,v['hits'],v['mae']) for k,v in out['total']['resumen'].items()])

if __name__=='__main__':
    main_report()

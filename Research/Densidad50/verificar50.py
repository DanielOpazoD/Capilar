"""Comprobar independencia de bancos, conservación de eventos y denominadores."""
from hashlib import sha256
import json
from pathlib import Path
import numpy as np
from banco50 import ROOT,OUT,HERE,EXAM
from examen50 import sealed
from centro50 import HANDS,FOLDER
from base49 import records,SENSOR,PILOT,FIT,VALID,TEST
from replica49 import HANDS as OLDER

def run_checks():
    sealed()
    prior = {i for _,ids in FIT+VALID+(PILOT,)+sum(TEST.values(),()) for i in ids}|set(OLDER)
    exam = set(EXAM[1])
    assert not (prior&exam or (exam|prior)&set(HANDS))
    hashes = set()
    count = 0
    for folder,r in records((EXAM,(FOLDER,HANDS))):
        path = folder/'clips'/(r['key']+'.mp4')
        h = sha256(path.read_bytes()).hexdigest()
        assert h==r['sha256']
        hashes.add(h)
        count += 1
    assert count==1728
    results = json.loads((ROOT/'resultados.json').read_text())
    assert len(results)==1152
    q = json.loads((HERE/'datos/Resultados50.json').read_text())
    for r in results:
        a,b = (r['predictions'][key] for key in ('49','50'))
        assert a['fp']==b['fp']
        if a['value']:
            assert a['value']==b['value']
        if b['value']:
            assert b['value']['at']-r['start']<=10.+1.e-7
    for arm in ('49','50'):
        p = [r['predictions'][arm] for r in results]
        a = q['summary'][arm]
        assert a['ok']==sum(v['ok'] for v in p)
        assert a['hits']==sum(v['hit'] for v in p)
        assert a['fp']==sum(v['fp'] for v in p)
        assert abs(a['mae']-np.mean([v['error'] for v in p if v['ok']]))<1.e-7
    for name in ('principal','desplazado'):
        geo = json.loads((ROOT/('sitio-'+name+'.json')).read_text())
        alt = json.loads((ROOT/('optico-'+name+'.json')).read_text())
        assert {x['key'] for x in geo if x['geo']}=={x['key'] for x in alt}
        report = json.loads((HERE/'datos'/('Localizacion-'+name+'.json')).read_text())['total']
        assert len(alt)==report['n']==sum(bool(x['geo']) for x in geo)
        assert not any(x['variant']=='nulo' for x in alt)
        for r in alt:
            assert r['geo']['radius']>0. and 0.<=r['geo']['target']<=1.
            if r['diagnostic']:
                assert np.isfinite(r['diagnostic']['delta']).all()
    print('Archivos verificados',count,'huellas SHA distintas',len(hashes),'manos',len(exam)+len(HANDS))
    print('Sin solapamiento por mano. Todos los cierres de 49 permanecen idénticos en 50.')

if __name__=='__main__':
    run_checks()

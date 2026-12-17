"""Reproducir la primera visita antes de que una rama heredada devuelva una cifra posterior."""
from pathlib import Path
from hashlib import sha256
from unittest.mock import patch
import tempfile,json,sys
import numpy as np
import candidato57 as c
from orden53 import conflict
from referencia36 import cut
from banco57 import ROOT,HERE,EXAMS,BANK,files,save,pool_init
from examen57 import results as frozen,sealed
from examenB45 import isolated

def tag():
    key = sealed()
    for line in (HERE/'orden.sha256').read_text().splitlines():
        h,f = line.split()
        if sha256((HERE/f).read_bytes()).hexdigest()!=h:
            raise ValueError('Cambió '+f)
    return sha256(key.encode()+(HERE/'orden.sha256').read_bytes()).hexdigest()

def bundle(path,m):
    e,_ = c.previous(m)
    if not e and not c.eligible(m):
        return m,None,None
    t,im,raw = c.decode(path)
    z = c.read(t,im,raw,c.initial_frame(path)) if len(t) and t[-1]>=7. else None
    v = c.inspect(m,z,True)
    e,_ = c.original(m,v)
    sample = c.shot(z,e) if v else None
    x = None
    if sample:
        at,a,b = sample
        x = c.predict_pair(*c.pair([(a,b)]),[at])[0]
        c.apply([(m,e,v,x)])
    return m,v,x

def earlier(path,m):
    if not conflict(m):
        return
    t = c.decode(path)[0]
    n = int(np.searchsorted(t,m['calls'][0]['at']+c.EPS,side='right'))
    with tempfile.TemporaryDirectory() as tmp:
        q = Path(tmp)/'anterior.mp4'
        cut(path,q,n)
        actual = c.decode(q)[0]
        if not 0<n<len(t) or len(actual)!=n or not np.allclose(actual,t[:n],atol=.0001,rtol=0.):
            raise ValueError('No se pudo comprobar el primer corte.')
        prior = c.first(q,c.analyze(q,c.SPACE),c.SPACE)
        return bundle(q,prior)

def run(path,arm='57'):
    if arm!='57':
        return c.run(path,arm)
    m = c.first(path,c.analyze(path,c.SPACE),c.SPACE)
    prev = earlier(path,m)
    if prev:
        e,d = c.decide(*prev)
        if e or d['wait']:
            return e,d
    return c.decide(*bundle(path,m))

def adjusted(k,h):
    rows = frozen(k,h)
    for i,r in enumerate(rows):
        m = r['reader']
        if not conflict(m):
            continue
        key = r['key']
        cached = ROOT/('orden-'+key+'.json')
        if cached.exists():
            data = json.loads(cached.read_text())
            assert data['tag']==tag()
            rows[i] = data['row']
            continue
        prev = earlier(files(BANK[k][0],r)[0],m)
        e,d = c.decide(*prev)
        if e or d['wait']:
            preds = dict(r['predictions'])
            preds['57'] = isolated(e,r)
            r = dict(r,predictions=preds,reader=prev[0],obs56=prev[1],obs57=prev[2],
                     diag=d,antes_de_orden=r['predictions']['57'])
        rows[i] = r
        save(cached,dict(tag=tag(),row=r))
    return rows

def main():
    import resumen57 as s,verificar57 as v
    pool_init()
    h = sealed()
    notes = []
    for k in EXAMS:
        for r in adjusted(k,h):
            if not r.get('antes_de_orden'):
                continue
            old = r['antes_de_orden']
            now = r['predictions']['57']
            def describe(p):
                return {k:p['value'][k] for k in ('at','t90')} if p['value'] else None
            notes.append(dict(key=r['key'],anterior=describe(old),primera=describe(now)))
            print('Cambio por orden temporal',notes[-1],flush=True)
            # En macOS los procesos descendientes no heredan el parche del proceso
            # padre. Ejecutar explícitamente el recorte y el video íntegro aquí.
            if 'verificar' in sys.argv:
                with patch.object(v,'run',run):
                    v.check((k,r,h))
        if k=='examen' and 'verificar' in sys.argv:
            with patch.object(v,'results',adjusted),patch.object(v,'run',run):
                v.main([k])
    save(HERE/'datos/Orden.json',dict(sello=tag(),previo=h,cambios=notes))
    with patch.object(s,'results',adjusted):
        s.main()

if __name__=='__main__':
    main()

"""Visitas fijas tras una propuesta. Mantener coordenadas, origen y votos de la primera visita."""
from hashlib import sha256
from pathlib import Path
import os,json,time,sys
import numpy as np
from concurrent.futures import ProcessPoolExecutor
from banco45 import load_track
from banco52 import ROOT as LAST
from banco53 import ROOT,BANK,EXAMS,records,verify,save
from preparar52 import cases as history,read as original
from preparar51 import files,pool_init
from base51 import baseline,open_video
from senal52 import capture,visit,later,EPS
from datos52 import vector,group,old,blocks
from explorar52 import sense

GAPS = (.70,1.45,2.40,3.60)

def construct(path,z,e,h,d=None,reason=None):
    if d is None:
        d,reason = capture(path,z,e)
    packet = dict(e=e,h=h,m=z['m'] if z else None,reason=reason,anchor=None)
    if 'base' not in d:
        return packet,[]
    packet['anchor'] = (d['base']+d['shift']).tolist()
    a,b = [visit(d,side) for side in ['a','b']]
    readings = [vector(a,e,d)]
    # Solo se necesita una nueva oportunidad temprana si hay una propuesta inicial.
    if e and abs(a['at']-e['at'])<=EPS and a['at']-a['onset']<9.8-EPS:
        angle = np.deg2rad(z['m']['pose'][2])
        orient = np.array([[np.cos(angle),np.sin(angle)],[-np.sin(angle),np.cos(angle)]])
        anchor = dict(base=d['base'],shift=d['shift'],mat=a['mat'],turn=orient)
        for dt in GAPS:
            ix = np.flatnonzero(z['at']>=a['at']+dt-EPS)
            if not len(ix):
                break
            end = float(z['at'][ix[0]])
            if end-a['onset']>=9.72-EPS:
                break
            if end-readings[-1]['at']<.25:
                continue
            v = later(path,z,anchor,end)
            if v:
                readings.append(vector(v,e,d))
    if b:
        readings.append(vector(b,e,d))
    return packet,readings

def timestamp(p):
    return p['span']>=9.8-EPS

def legacy(meta,seq):
    # La primera y la última oportunidad originales se conservan para la comparación.
    return dict(meta,calls=seq[:1]+([seq[-1]] if len(seq)>1 and timestamp(seq[-1]) else []))

def infer(b):
    if b is None:
        return []
    return [dict(x,**y) for x,y in zip(sense(b),blocks(b),strict=True)]

def merge(packets,b,values):
    for packet in packets:
        series = [values[j] for j in packet['ix']]
        packet['calls'] = series
        packet['e51'] = old(packet,series[0] if series else None,packet['anchor'])

def observe(path):
    z,(e,h) = open_video(path)
    packet,data = construct(path,z,e,h)
    packet['ix'] = list(range(len(data)))
    b = group(data) if data else None
    merge([packet],b,infer(b))
    return packet,b,z

def datasets(name):
    if name=='historia':
        for previous in ('control','piloto','examen','transferencia'):
            yield from history(previous)
        return
    folder,ids = BANK[name]
    for seed in ids:
        while not (folder/f'{seed}.json').exists():
            time.sleep(2.)
        yield from records(((folder,[seed]),))

def source(task):
    name,folder,r = task
    file = ROOT/'vistas'/(r['key']+'.npz')
    if file.exists():
        return
    path,meta = files(folder,r)
    z = load_track(meta)
    if name=='historia':
        header,d = original(r)
        p,s = construct(path,z,header['e'],header['h'],d,header['reason'])
    else:
        assert sha256(path.read_bytes()).hexdigest()==r['sha256']
        e,h = baseline(path,z,r['cuts']['10']['47'])
        p,s = construct(path,z,e,h)
    d = group(s) if s else {}
    with file.with_suffix('.part').open('wb') as out:
        np.savez(out,meta=json.dumps(p,allow_nan=False),**d)
    file.with_suffix('.part').replace(file)

def assemble(rows):
    bags,packets,n = [],[],0
    for r in rows:
        with np.load(ROOT/'vistas'/(r['key']+'.npz'),allow_pickle=False) as tmp:
            d = dict(tmp)
        p = json.loads(str(d.pop('meta')))
        k = len(d.get('at',[]))
        p['ix'] = list(range(n,n+k))
        n += k
        if k:
            bags.append(d)
        packets.append(p)
    b = {k:np.concatenate([d[k] for d in bags]) for k in bags[0]} if bags else None
    merge(packets,b,infer(b))
    return [dict(r,reader=p) for r,p in zip(rows,packets,strict=True)],b

def collect(names):
    verify()
    (ROOT/'vistas').mkdir(exist_ok=True)
    pool_init()
    start = time.monotonic()
    with ProcessPoolExecutor(int(os.getenv('NCPU','5')),initializer=pool_init) as pool:
        for name in names:
            start_group = time.monotonic()
            rows = []
            # Preparar imágenes y trayectorias de la prueba, sin inferir con 53.
            chunk = []
            for folder,r in datasets(name):
                rows.append(r)
                chunk.append((name,folder,r))
                if len(chunk)==240:
                    list(pool.map(source,chunk,chunksize=4))
                    chunk = []
                    if len(rows)%480==0:
                        print(name,len(rows),round(time.monotonic()-start,1),flush=True)
            list(pool.map(source,chunk,chunksize=4))
            assert len(rows)==len({r['key'] for r in rows})
            if name in ('historia','piloto'):
                items,b = assemble(rows)
                np.savez(ROOT/(name+'.npz'),**b)
                save(ROOT/(name+'.json'),items)
                print('lecturas',len(b['at']),flush=True)
            print('completo',name,len(rows),round(time.monotonic()-start_group,1),flush=True)

def dataset(name):
    if name not in ('historia','piloto'):
        raise ValueError('Usar el examen sellado')
    with np.load(ROOT/(name+'.npz'),allow_pickle=False) as z:
        return json.loads((ROOT/(name+'.json')).read_text()),dict(z)

if __name__=='__main__':
    collect(sys.argv[1:] or ['historia','piloto',*EXAMS])

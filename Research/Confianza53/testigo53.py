"""Releer cuarto a cuarto el disco óptico. El reposo nunca entra en la estimación temporal."""
import cv2 as cv
import numpy as np
from seguir51 import motion,projection,CORE,sample,EPS
from preparar51 import files,pool_init
from banco45 import load_track
from observar53 import datasets
from banco53 import ROOT,save

def fresh(path,start,end):
    """Cambio de imagen distribuido. Un píxel aislado no prueba que avance la adquisición."""
    cap = cv.VideoCapture(str(path),cv.CAP_FFMPEG,[cv.CAP_PROP_N_THREADS,1])
    ref = None
    count = 0
    try:
        while True:
            ok,im = cap.read()
            if not ok:
                break
            sec = cap.get(cv.CAP_PROP_POS_MSEC)/1000.
            if sec>end+EPS:
                break
            if sec<=start+EPS:
                ref = im
                continue
            if ref is None or ref.shape!=im.shape:
                break
            if count==0:
                ref_small = cv.resize(ref.astype('f'),(14,24),interpolation=cv.INTER_AREA)
            small = cv.resize(im.astype('f'),(14,24),interpolation=cv.INTER_AREA)
            delta = np.linalg.norm(small-ref_small,axis=2)
            # Movimiento o cambio de tono sobre una parte de la toma. Solo indica cuadros distintos.
            if np.mean(delta>1.10)>=.12:
                count += 1
                if count>=2:
                    return True
        return False
    finally:
        cap.release()

def amounts(t,values,begin,end):
    i = (t>begin-EPS)&(t<=end+EPS)
    if i.sum()<2:
        return None
    return np.median(values[i],axis=0)

def witness(path,z,anchor,at,first):
    v = motion(path,z,at)
    if not v:
        return None
    shift = np.asarray(anchor)-v['base']
    points = np.vstack([shift+v['r']*CORE@v['turn'],v['shaft']])
    a,valid = sample(v['images'],v['mat'],points)
    if not valid[:,:49].all() or valid[:,49:].mean()<.95:
        return None
    q = 100.*np.log(a.clip(.025,.98))
    q -= np.median(q[:,49:],axis=1,keepdims=True)
    angle = np.mod(np.arctan2(CORE[:,1],CORE[:,0])+np.pi/4,2.*np.pi)
    region = np.floor(angle*2./np.pi).astype(int)
    rgb = np.stack([np.median(q[:,:49][:,region==i],axis=1) for i in range(4)],axis=1)
    r,g,b = rgb.transpose(2,0,1)
    c = .45*g+b-1.45*r
    t = v['age']
    end = at-z['m']['onset']
    values = np.stack([c,r,g-r,b-r],axis=1)
    blocks = [amounts(t,values,end-i-.52,end-i) for i in (0.,.55,1.10,1.65,2.20)]
    if any(x is None for x in blocks):
        return None
    values0 = amounts(t,values,first-z['m']['onset']-.54,first-z['m']['onset'])
    if values0 is None:
        return None
    # Ruido cuadro a cuadro e incremento coherente de dos canales en la misma región.
    noise = .09+np.median(abs(np.diff(c[t>=end-2.8],axis=0)),axis=0)
    def compare(left,right):
        dc,dr,dg,db = left-right
        strong = (dc>2.5*noise)&(dc>.50*abs(dr))&(dg>0.)&(db>0.)
        return dict(delta=float(np.median(dc)),light=float(np.median(abs(dr))),
                  snr=float(np.median(dc/noise)),votes=int(strong.sum()))
    return dict(since=compare(values0,blocks[0]),recent=compare(blocks[1],blocks[0]),
           final=compare(blocks[2],blocks[0]),earlier=compare(blocks[4],blocks[2]),
           noise=float(np.median(noise)),coverage=int(len(t)))

def extend(meta,b,k):
    p = meta['calls'][k]
    v = meta['trust'][k]
    index = meta['ix'][k]
    c = b['dense'][index]
    dt = (p['span']-.74)/90
    dx = np.diff(c[:,0])
    j = max(0,len(dx)-int(1.4/dt))
    v['noise'] = float(np.median(abs(dx[j:])))
    v['variation'] = float(np.ptp(c[j:,0]))
    v['gap'] = p['at']-meta['calls'][0]['at']

def attach(meta,b,path,z,cache=None):
    calls = meta['calls']
    if not calls:
        return
    start = calls[0]['at']
    for k,(p,u) in enumerate(zip(calls,meta['trust'],strict=True)):
        extend(meta,b,k)
        u['witness'] = None
        u['fresh'] = False
        # Estas funciones solo consultan el tramo que termina en p.
        useful = k>0 or (not meta['e51'] and p['has'] and max(p['p'],p['veto'])>=.55)
        if useful:
            if cache is not None:
                u.update(cache[k])
            else:
                u['witness'] = witness(path,z,meta['anchor'],p['at'],start)
                if k:
                    u['fresh'] = fresh(path,start,p['at'])

def pilot_one(job):
    folder,r = job
    m = r['reader']
    path,track = files(folder,r)
    z = load_track(track)
    first = m['calls'][0]['at']
    items = []
    for k,p in enumerate(m['calls']):
        if k>0 or (not m['e51'] and p['has'] and max(p['p'],p['veto'])>=.55):
            items.append(dict(witness=witness(path,z,m['anchor'],p['at'],first),
                         fresh=bool(k and fresh(path,first,p['at']))))
        else:
            items.append({})
    return r['key'],items

def pilot(name):
    import os,json
    from concurrent.futures import ProcessPoolExecutor
    if name not in ('historia','piloto'):
        raise ValueError(name)
    rows = json.loads((ROOT/(name+'-prev.json')).read_text())
    folders = {r['key']:f for f,r in datasets(name)}
    jobs = [(folders[r['key']],r) for r in rows if r['reader']['calls']]
    with ProcessPoolExecutor(int(os.getenv('NCPU','4')),initializer=pool_init) as pool:
        d = dict(pool.map(pilot_one,jobs,chunksize=3))
    save(ROOT/f'{name}-votos.json',d)
    print(name,len(d),flush=True)

if __name__=='__main__':
    for name in ['piloto','historia']:
        pilot(name)

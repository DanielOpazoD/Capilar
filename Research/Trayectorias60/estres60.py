"""Intervención sobre el video sin cambiar el reloj del simulador."""
from concurrent.futures import ProcessPoolExecutor
from hashlib import sha256
from pathlib import Path
import json,os,subprocess,sys,time
import numpy as np
import cv2 as cv
from banco60 import HERE,ROOT,pool_init,save,files
from previa60 import obtain
from posicion60 import absolute
from candidato60 import visit,decide
from examen60 import isolated,overview
from informe60 import changes

FOLDER = ROOT/'estres'
def inputs():
    for k,n in [('examen',32),('final',16)]:
        rows = obtain(k)
        use = set(sorted(set(r['seed'] for r in rows))[:n])
        for r in rows:
            if r['seed'] in use:
                yield k,r

def transform(k,r,move):
    path = files(ROOT/k,r)[0]
    assert sha256(path.read_bytes()).hexdigest()==r['sha256']
    dest = FOLDER/(r['key']+('-elastico' if move else '-fijo')+'.mp4')
    if dest.exists():
        return dest
    tmp = dest.with_suffix('.tmp.mp4')
    fps,w = r['fps'],r['width']
    h = w*16//9
    scale = w/90.
    cy,cx = np.indices((h,w),dtype='f')
    rng = np.random.default_rng([60631,r['seed']])
    amp = float(rng.uniform(1.8,3.4))
    direction = rng.uniform(0.,np.pi)
    speed = rng.uniform(.6,1.3)
    cs,sn = np.cos(direction),np.sin(direction)
    spot = np.r_[r['axis_xy'],1.]
    cmd = ['ffmpeg','-v','error','-nostdin','-y','-f','rawvideo','-pixel_format','bgr24',
           '-s',f'{w}x{h}','-framerate',str(fps),'-i','pipe:0','-an','-c:v','libx264',
           '-threads','1','-preset','veryfast','-pix_fmt','yuv420p','-crf','16',
           '-tune','zerolatency','-x264-params','bframes=0:rc-lookahead=0:mbtree=0:scenecut=0',str(tmp)]
    cap = cv.VideoCapture(str(path),cv.CAP_FFMPEG,[cv.CAP_PROP_N_THREADS,1])
    stamps = []
    try:
        with subprocess.Popen(cmd,stdin=subprocess.PIPE) as process:
            while True:
                ok,img = cap.read()
                if not ok:
                    break
                sec = cap.get(cv.CAP_PROP_POS_MSEC)/1000.
                stamps.append(sec)
                assert img.shape==(h,w,3)
                t = sec-r['start']
                if move and t>0.:
                    x,y = ((absolute(r,t)@spot)[:2]+.5)*scale-.5
                    u,v = (cx-float(x))/scale,(cy-float(y))/scale
                    d = np.exp(-(u*u+v*v)/195.)
                    change = amp*(1.-np.exp(-5.*t))*(np.exp(-.6*t)+.44*np.sin(3.4*speed*t))
                    a = (float(cs)*u+float(sn)*v)/9.
                    b = (float(cs)*v-float(sn)*u)/9.
                    mag = d*float(scale*change)
                    imx = cx+mag*(.7*a+.5*b)
                    imy = cy+mag*(.5*a-.7*b)
                    img = cv.remap(img,imx.astype('f'),imy.astype('f'),cv.INTER_CUBIC,borderMode=cv.BORDER_REPLICATE)
                process.stdin.write(img.tobytes())
    finally:
        cap.release()
    assert process.returncode==0
    dec = cv.VideoCapture(str(tmp),cv.CAP_FFMPEG,[cv.CAP_PROP_N_THREADS,1])
    out = []
    while dec.grab():
        out.append(dec.get(cv.CAP_PROP_POS_MSEC)/1000.)
    dec.release()
    assert len(out)==len(stamps) and np.allclose(out,stamps,atol=1.e-5,rtol=0.)
    tmp.replace(dest)
    return dest

def process(job):
    k,r,move,arm = job
    path = transform(k,r,move)
    if not arm:
        return
    result = FOLDER/(path.stem+'.json')
    if result.exists():
        return json.loads(result.read_text())
    args = visit(path)
    pred = {}
    for a in ('59',arm):
        e,d = decide(*args,a)
        pred[a] = isolated(e,r)
    record = dict(seed=r['seed'],key=r['key'],T=r['T'],bank=k,predictions=pred,
                  move=move,sha256=sha256(path.read_bytes()).hexdigest())
    save(result,record)
    return record

def main(render):
    from examen60 import sealed
    h = sha256(Path(__file__).read_bytes()+(HERE/'Estres.md').read_bytes()+sealed().encode()).hexdigest()
    FOLDER.mkdir(exist_ok=True)
    check = FOLDER/'sello'
    if not check.exists():
        check.write_text(h)
    assert check.read_text()==h
    arm = None
    if not render:
        from elegido60 import SELECTED,tag
        arm = SELECTED
        tag()
    jobs = [(k,r,b,arm) for k,r in inputs() for b in (False,True)]
    assert len(jobs)==960
    rows = []
    start = time.monotonic()
    with ProcessPoolExecutor(int(os.getenv('NCPU','6')),initializer=pool_init) as pool:
        for i,u in enumerate(pool.map(process,jobs),1):
            rows.append(u)
            if i%60==0:
                print(i,round(time.monotonic()-start,1),flush=True)
    if render:
        return
    result = dict(sello=tag(),prueba=h)
    for name,group in [('fijo',rows[::2]),('elastico',rows[1::2])]:
        result[name] = dict(resumen=overview(group,('59',arm)),diferencias=changes(group,arm))
    pairs = list(zip(rows[::2],rows[1::2],strict=True))
    assert all(a['key']==b['key'] and a['sha256']!=b['sha256'] for a,b in pairs)
    for key in ('59',arm):
        p = [(a['predictions'][key],b['predictions'][key]) for a,b in pairs]
        d = [abs(a['value']['t90']-b['value']['t90']) for a,b in p if a['ok'] and b['ok']]
        result[key] = dict(comunes=len(d),cambio_medio=float(np.mean(d)),mediana=float(np.median(d)),
           ganadas=sum(b['ok'] and not a['ok'] for a,b in p),perdidas=sum(a['ok'] and not b['ok'] for a,b in p),
           falsos_aparecidos=sum(b['fp'] and not a['fp'] for a,b in p))
    save(HERE/'datos/Estres.json',result)
    print(result['fijo']['diferencias']['newfp'],result['elastico']['diferencias']['newfp'])

if __name__=='__main__':
    main('render' in sys.argv)

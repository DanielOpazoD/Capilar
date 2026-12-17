"""Control local con la cámara de 49, el movimiento de 51 y el mismo déficit óptico promedio."""
from concurrent.futures import ProcessPoolExecutor
from hashlib import sha256
from unittest.mock import patch
from pathlib import Path
import json,os,sys,time,subprocess
import cv2 as cv
import numpy as np
from scipy.optimize import brentq
from banco54 import ROOT,HERE,verify,BANK,prev,save
from replica54 import NEW,batch
from banco51 import geometry,CameraMotion,series,decode,read,initial_frame,save_track
from camara49 import motion,remaining,F
from preparar51 import pool_init
from gradiente54 import map_at,X,Y

HANDS = range(1557001,1557097)
DIR = ROOT/'onda'

def fields(hand,r,t):
    # Trece demoras discretas independientes de la orientación de la cámara.
    pixels = hand.layers[hand.target][0]
    _,weight = hand.local(r)
    w = hand.d.shape[1]
    y,x = np.divmod(pixels,w)
    theta = r['direction']
    dx = (x+.5)*90/w-.5-hand.xy[0]
    dy = (y+.5)*90/w-.5-hand.xy[1]
    axis = dx*np.cos(theta)+dy*np.sin(theta)
    group = np.rint(6.+axis).clip(0,12).astype(int)
    mass = np.bincount(group,weights=weight,minlength=13)
    delay = r['delay54']*np.arange(13)/12.
    def fractions(time):
        return 10.**(-(np.maximum(0.,time-delay)/r['tau54'])**r['shape54'])
    goal = brentq(lambda s:float(mass@fractions(s))-.1,0.,10.)
    curves = fractions(t[:,None])
    deficit = curves@mass
    return curves,group,weight,deficit,float(goal)

def render(self,r,dest,cv):
    h,w = self.d.shape[:2]
    fps = r['fps']
    rng = np.random.default_rng(r['noise'])
    t = np.arange(-round(r['start']*fps),10*fps+1)/fps
    u = np.maximum(t,0.)
    pulse = np.clip((t+1.6)/.35,0,1)
    curves,group,weight,deficit,goal = fields(self,r,t)
    r = dict(r,T=goal)
    other = (remaining(t,r['other'],1.24)*pulse*.94).astype(F)
    occ = np.clip(np.maximum((-1.67-t)/.39,t/r['release']),0,1)
    shift = (motion(t,r)*w/90).astype(F)
    wb = (r['wb']*np.exp(-u/1.38)*(t>=0))[:,None]*np.array([.5,1.,1.24])
    gain = ((1.+wb+r['flicker']*np.sin(2*np.pi*1.45*t+r['phase'])[:,None])*self.gain).astype(F)
    loc,xx,yy,brightness,trail = self.light(r,t,w)
    gain *= 1.+(r['pulse']*(t>=0)*np.sin(.76*u+r['phase2']))[:,None]
    tint = np.asarray(r['tint'],dtype=F)
    scale = F(-.50/r['radius']**2)
    grid = np.linspace(0.,1.,65536)
    knee = r['knee'] if r['auto'] else 0.
    grid = grid*(1.+knee)/(1.+knee*grid)
    grid = (grid+r['black'])/(1.+r['black'])
    exposure = np.ones(3,dtype=F)
    reference = None
    rate = 1.-np.exp(-1./(fps*r['lag']))
    path = dest/(r['key']+'.mp4')
    cmd = ['ffmpeg','-nostdin','-v','error','-y','-f','rawvideo','-pixel_format','rgb24',
          '-s',f'{w}x{h}','-r',str(fps),'-i','pipe:0','-an','-c:v','libx264','-threads','1',
          '-preset','veryfast','-crf',str(r['crf']),'-pix_fmt','yuv420p','-tune','zerolatency',
          '-x264-params','bframes=0:rc-lookahead=0:mbtree=0:scenecut=0',str(path)]
    lut = np.rint(255*grid**(1./self.gamma)).astype('uint8')
    with subprocess.Popen(cmd,stdin=subprocess.PIPE) as proc:
        for k,sec in enumerate(t):
            rgb = self.rest.copy()
            flat = rgb.reshape(-1,3)
            d = deficit[k]
            # Cambia la distribución entre zonas. La media es la misma en los dos miembros del par.
            patch_deficit = (curves[k,group].astype(F) if r['wave'] else np.full(len(group),d,dtype=F))
            if sec>=0:
                assert abs(weight@patch_deficit-d)<1.e-5
            ix,(a,b,c),_ = self.layers[self.target]
            local = patch_deficit[:,None]*F(pulse[k]*r['amp'])
            flat[ix] += local*(a+local*(b+local*c))
            if r['neighbor']:
                ix,(a,b,c),shine = self.layers[self.other]
                v = other[k]
                flat[ix] += v*(a+v*(b+v*c))+shine*F(.1*(sec>=0)*np.exp(-u[k]/2.25))
            if brightness[k]>0:
                px,py = trail[k]
                flat[loc] += brightness[k]*np.exp(scale*((xx-px)**2+(yy-py)**2))[:,None]*tint
            if occ[k]<1.:
                ix,color,shade = self.operator(occ[k])
                rgb *= shade[:,:,None]
                flat[ix] = color
            rgb = cv.GaussianBlur(rgb,(0,0),self.sigma)
            if sec>0.:
                x,y = shift[k]
                rgb = cv.warpAffine(rgb,np.array([[1,0,x],[0,1,y]],'f'),(w,h),borderMode=cv.BORDER_REPLICATE)
            rgb *= gain[k]
            if r['auto']:
                # Solo realimenta medias de fotogramas recibidos. No utiliza T,
                # la máscara verdadera ni el instante de retirada.
                metered = rgb[::6,::6].mean((0,1)).clip(.01)
                if reference is None:
                    reference = metered
                target = np.log(reference/metered)
                log_gain = r['adapt']*(.62*target.mean()+.38*target)
                rgb *= exposure
                exposure += rate*(np.exp(log_gain).clip(.6,1.5)-exposure)
            rgb += rng.standard_normal(rgb.shape,dtype=F)*F(self.noise)
            proc.stdin.write(lut[np.rint(rgb.clip(0.,1.)*65535).astype('uint16')].tobytes())
    if proc.returncode:
        raise RuntimeError(path)
    return dict(r,glove=self.glove,n=self.n,side=self.side,target=self.target,center=self.xy.tolist(),
                sha256=sha256(path.read_bytes()).hexdigest())


def probe(z):
    # Se desconoce la orientación verdadera, la condición y el tiempo simulado.
    data = map_at(z)
    if data is None:
        return None
    t,c,r = data[:3]
    angle = np.deg2rad(z['m']['pose'][2])
    def vector(channel):
        a = channel[:,:25]
        a = a-np.median(a[-7:],0)
        initial = np.median(a[:4],0)
        # Regularizar amplitudes débiles hacia el contraste compartido. No excluir parches.
        scale = np.maximum(1.,.50*initial+.50*np.median(initial))
        local = (a/scale).clip(-.25,1.25)
        index = np.trapezoid(local,t,axis=0)
        du,dv = (index@X/50.),(index@Y/50.)
        return [du*np.cos(angle)-dv*np.sin(angle),du*np.sin(angle)+dv*np.cos(angle)]
    return dict(color=vector(c),rojo=vector(r))

def job(seed):
    out = DIR/f'{seed}.json'
    if out.exists():
        return
    with patch.dict(prev.old.BANK,onda=(DIR,HANDS)):
        templates = list(series('onda',seed))
    rng = np.random.default_rng([5461,seed])
    delay = [.30,.75,1.50][(seed-HANDS.start)%3]
    conf = dict(delay54=delay,direction=float(rng.uniform(-np.pi,np.pi)),
        tau54=float(rng.uniform(1.4,7.7)),shape54=float(rng.uniform(.78,1.85)))
    hand,_,spot,axis = geometry(templates[2],0.)
    rows = []
    for j in range(4):
        base = templates[2+j//2]
        key = sha256(f'onda54-{seed}-{j}'.encode()).hexdigest()[:24]
        data = dict(base,**conf,spot_xy=spot.tolist(),axis_xy=axis.tolist(),wave=bool(j%2),key=key)
        proxy = CameraMotion(data)
        r = render(hand,data,DIR/'clips',proxy)
        assert proxy.n==10*r['fps']
        path = DIR/'clips'/(key+'.mp4')
        times,im,raw = decode(path)
        z = read(times,im,raw,initial_frame(path))
        save_track(DIR/(key+'.npz'),z)
        rows.append(dict(r,probe=probe(z)))
    assert np.ptp([r['T'] for r in rows])<1.e-9
    save(out,rows)

def main():
    with patch.dict(BANK,onda=(DIR,HANDS),**{k:batch(k)[1:] for k in NEW}):
        verify()
    (DIR/'clips').mkdir(exist_ok=True,parents=True)
    stamp = DIR/'sello'
    h = sha256(b''.join((HERE/k).read_bytes() for k in ('Ondas.md','onda54.py','gradiente54.py'))).hexdigest()
    if not stamp.exists():
        stamp.write_text(h)
    assert stamp.read_text()==h
    now = time.monotonic()
    with ProcessPoolExecutor(int(os.getenv('NCPU','9')),initializer=pool_init) as pool:
        for j,_ in enumerate(pool.map(job,HANDS),1):
            if j%8==0:
                print(j,round(time.monotonic()-now,1),flush=True)

if __name__=='__main__':
    main()

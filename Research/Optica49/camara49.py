"""Intervención factorial. Las cuatro tomas normales comparten tejido, geometría y ruido."""
from concurrent.futures import ProcessPoolExecutor
from hashlib import sha256
from pathlib import Path
from unittest.mock import patch
import os,time,sys,subprocess
import cv2 as cv
import numpy as np
import torch
from base49 import PILOT,SENSOR,save
from frentes48 import Spatial,BANK,design as scene
from banco47 import baseline,curve,decode,read,initial_frame,save_track
from analizar47 import measure
from simular33 import motion,remaining

F = np.float32
CASES = {'piloto':PILOT,'sensor':SENSOR}

def profile(t,r):
    if r['variant']=='activo':
        return baseline(t,r)
    if r['variant']=='parcial' and r['smooth']:
        return .11+.89*baseline(t,r)
    return curve(t,r)

def design(name,seed):
    with patch.dict(BANK,**CASES):
        a,_,_,b,c,n = list(scene(name,seed))
    rng = np.random.default_rng([49011,seed])
    new = name=='sensor'
    # El automatismo y la intensidad del foco son independientes del reloj tisular.
    common = dict(noise=490000000+seed,peak=float(rng.uniform(.4,7.1)),
        light_seconds=float(rng.uniform(.55,3.85 if new else 3.)),kind='pulpejo',
        tint=rng.uniform(.78 if new else .87,1.18,3).tolist(),
        drift=float(rng.uniform(.13,1.45)),extent=float(rng.uniform(2.2,10.5)),
        lag=float(rng.uniform(.19,1.45)),adapt=float(rng.uniform(.25,.85)),
        knee=float(rng.uniform(.12,.55 if new else .35)),extra=0.,shadow=0.,
        black=float(rng.uniform(.0001,.007)),smooth=bool(seed%2),
        profile='variable' if new and seed%3==0 else 'estable',
        crf=int(rng.choice([18,22,26,28] if new else [18,22,25])))
    power = float(rng.uniform(.08,.48 if new else .37))
    active = dict(a,group='parcial',T=None,duration=float(rng.uniform(10.2,14.5)))
    for k,r,glare,auto in [('base',a,False,False),('brillo',a,True,False),
               ('camara',a,False,True),('ambos',a,True,True),('reanuda',b,True,True),
               ('parcial',c,True,True),('nulo',n,True,True),('activo',active,True,True)]:
        q = dict(r,**common,variant=k,spec=glare,auto=auto,sweep=power if glare else 0.,
                 key=sha256(f'49/{seed}/{k}'.encode()).hexdigest()[:24])
        if q['T']:
            assert 0.<q['T']<10. and abs(profile(q['T'],q)-.10)<1.e-6
        elif k!='nulo':
            assert profile(10.,q)>.10
        yield q

class Camera(Spatial):
    """Escena 48 con ganancia realimentada, balance por canal y curva con hombro."""
    def light(self,r,t,w):
        loc,x,y,bright,path = super().light(r,t,w)
        if r['profile']=='variable':
            # Segundo pulso y rotación adicional reservados al examen.
            v = np.maximum(0.,t)
            bright = bright+.43*r['sweep']*(t>0)*np.exp(-.5*((v-5.4)/1.17)**2)
            path[:,0] += 2.4*np.sin(1.31*v)
        return loc,x,y,bright,path
    def render(self,r,dest):
        h,w = self.d.shape[:2]
        fps = r['fps']
        rng = np.random.default_rng(r['noise'])
        t = np.arange(-round(r['start']*fps),10*fps+1)/fps
        u = np.maximum(t,0.)
        pulse = np.clip((t+1.6)/.35,0,1)
        deficit = profile(t,r)
        other = (remaining(t,r['other'],1.24)*pulse*.94).astype(F)
        occ = np.clip(np.maximum((-1.67-t)/.39,t/r['release']),0,1)
        shift = (motion(t,r)*w/90).astype(F)
        wb = (r['wb']*np.exp(-u/1.38)*(t>=0))[:,None]*np.array([.5,1.,1.24])
        gain = ((1.+wb+r['flicker']*np.sin(2*np.pi*1.45*t+r['phase'])[:,None])*self.gain).astype(F)
        loc,xx,yy,brightness,trail = self.light(r,t,w)
        gain *= 1.+(r['pulse']*(t>=0)*np.sin(.76*u+r['phase2']))[:,None]
        tint = np.asarray(r['tint'],dtype=F)
        scale = F(-.50/r['radius']**2)
        field,weight = self.local(r)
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
                # Función creciente del déficit entre 0 y 1. La media ponderada
                # sigue siendo d, incluso con la dirección opuesta o una pausa.
                patch_deficit = F(d)*(1.+field*F(1.-d))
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

def work(pair):
    name,seed = pair
    torch.set_num_threads(1)
    root = CASES[name][0]
    out = root/f'{seed}.json'
    if out.is_file():
        return
    items = list(design(name,seed))
    hand = Camera(items[0])
    rows = []
    common = {}
    for v in items:
        r = hand.render(v,root/'clips')
        path = root/'clips'/(v['key']+'.mp4')
        t,im,raw = decode(path)
        assert abs(t[-1]-r['start']-10.)<1.e-5
        if v['group']=='normal':
            prefix = im[t<r['start']-1.e-6]
            prev = common.setdefault(v['auto'],prefix)
            assert np.array_equal(prefix,prev)
        rest = initial_frame(path)
        z = read(t,im,raw,rest)
        save_track(root/(v['key']+'.npz'),z)
        e = measure(t,im,raw,rest)[0]['47']
        rows.append(dict(r,cuts={'10':{'47':e}}))
    save(out,rows)

if __name__=='__main__':
    jobs = []
    for name in sys.argv[1:] or CASES:
        folder,ids = CASES[name]
        (folder/'clips').mkdir(exist_ok=True,parents=True)
        h = sha256(Path(__file__).read_bytes()).hexdigest()
        tag = folder/'sello'
        if not tag.exists():
            tag.write_text(h)
        assert tag.read_text()==h
        jobs.extend((name,seed) for seed in ids)
    start = time.monotonic()
    with ProcessPoolExecutor(int(os.getenv('NCPU','7'))) as pool:
        for i,_ in enumerate(pool.map(work,jobs),1):
            if i%12==0:
                print(i,round(time.monotonic()-start,1),flush=True)

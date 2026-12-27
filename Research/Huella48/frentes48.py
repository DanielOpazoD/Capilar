"""Intervenciones de espacio y luz. El déficit medio y su cruce permanecen fijos."""
from concurrent.futures import ProcessPoolExecutor
from hashlib import sha256
from pathlib import Path
from unittest.mock import patch
import json,os,subprocess,sys,time
import cv2 as cv
import numpy as np
import torch
from banco48 import ROOT,save
from banco47 import Pair,curve,decode,read,initial_frame,save_track
from analizar47 import measure
from simular33 import motion,remaining
import plazo47

F = np.float32
BANK = {'curso':(ROOT/'curso',range(1483001,1483097)),
        'espacio':(ROOT/'espacio',range(1484001,1484097))}

def design(name,seed):
    with patch.object(plazo47,'SEEDS',BANK[name][1]):
        a,b,c,_ = list(plazo47.trials(seed))
    rng = np.random.default_rng([seed,48044])
    index = seed-BANK[name][1].start
    angle = float(rng.uniform(-np.pi,np.pi))
    amplitude = float(rng.uniform(.42,.83))
    glare = float(rng.uniform(.10,.38))
    shadow = float(rng.uniform(.09,.33))
    common = dict(angle=angle,gradient=amplitude,radial=index%4==0,
                 peak=float(rng.uniform(.9,6.8)),light_seconds=float(rng.uniform(.6,2.9)),
                 noise=480000000+seed,spot=0.,extra=float(rng.uniform(.025,.095)),
                 crf=int(rng.choice([17,22,25] if name=='curso' else [18,23,27])))
    # Los dos primeros contrastan direcciones opuestas, el tercero solo cambia la luz.
    # Las últimas tres ramas comparten la misma luz que la tercera.
    for k,r,sign,lit in [('directo',a,1,False),('inverso',a,-1,False),
           ('luz',a,1,True),('reanuda',b,1,True),('detenido',c,1,True),
           ('nulo',dict(a,T=None,group='control'),1,True)]:
        yield dict(r,**common,variant=k,sign=sign,sweep=glare if lit else 0.,spec=lit,
                   shadow=shadow if lit else 0.,key=sha256(f'48/{seed}/{k}'.encode()).hexdigest()[:24])

class Spatial(Pair):
    def local(self,r):
        ix,(a,b,c),_ = self.layers[self.target]
        w = self.d.shape[1]
        y,x = np.divmod(ix,w)
        x = (x+.5)*90/w-.5-self.xy[0]
        y = (y+.5)*90/w-.5-self.xy[1]
        source = np.hypot(x,y)-6. if r['radial'] else x*np.cos(r['angle'])+y*np.sin(r['angle'])
        weight = np.linalg.norm(a+b+c,axis=1).astype(float)
        weight /= weight.sum()
        field = np.tanh(source/4.)
        field -= field@weight
        field *= r['sign']*r['gradient']/np.max(np.abs(field))
        assert abs(field@weight)<1.e-6 and abs(field).max()<1.
        return field.astype(F),weight

    def render(self,r,dest):
        h,w = self.d.shape[:2]
        fps = r['fps']
        rng = np.random.default_rng(r['noise'])
        t = np.arange(-round(r['start']*fps),10*fps+1)/fps
        u = np.maximum(t,0.)
        pulse = np.clip((t+1.6)/.35,0,1)
        deficit = curve(t,r)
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
        # Una sombra con penumbra móvil y una rampa de exposición de campo completo.
        shadow = r['shadow']*np.exp(-.5*((u-r['peak']-.7)/1.65)**2)*(t>0.)
        exposure = r['extra']*r['spec']*np.sin(.91*u+r['phase2'])*(t>0.)
        screen = np.arange(w,dtype=F)/w
        path = dest/(r['key']+'.mp4')
        cmd = ['ffmpeg','-nostdin','-v','error','-y','-f','rawvideo','-pixel_format','rgb24',
              '-s',f'{w}x{h}','-r',str(fps),'-i','pipe:0','-an','-c:v','libx264','-threads','1',
              '-preset','veryfast','-crf',str(r['crf']),'-pix_fmt','yuv420p','-tune','zerolatency',
              '-x264-params','bframes=0:rc-lookahead=0:mbtree=0:scenecut=0',str(path)]
        lut = np.rint(255*np.linspace(0.,1.,65536)**(1./self.gamma)).astype('uint8')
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
                if shadow[k]>0.:
                    edge = .5+.38*np.sin(.85*sec+r['phase'])
                    rgb *= (1.-shadow[k]/(1.+np.exp((screen-edge)*14.)))[None,:,None]
                rgb = cv.GaussianBlur(rgb,(0,0),self.sigma)
                if sec>0.:
                    x,y = shift[k]
                    rgb = cv.warpAffine(rgb,np.array([[1,0,x],[0,1,y]],'f'),(w,h),borderMode=cv.BORDER_REPLICATE)
                rgb *= gain[k]*(1.+exposure[k])
                rgb += rng.standard_normal(rgb.shape,dtype=F)*F(self.noise)
                proc.stdin.write(lut[np.rint(rgb.clip(0.,1.)*65535).astype('uint16')].tobytes())
        if proc.returncode:
            raise RuntimeError(path)
        return dict(r,glove=self.glove,n=self.n,side=self.side,target=self.target,center=self.xy.tolist(),
                    sha256=sha256(path.read_bytes()).hexdigest())

def job(job):
    name,seed = job
    torch.set_num_threads(1)
    folder = BANK[name][0]
    result = folder/f'{seed}.json'
    if result.exists():
        return
    items = list(design(name,seed))
    scene = Spatial(items[0])
    out = []
    history = None
    for r in items:
        item = scene.render(r,folder/'clips')
        movie = folder/'clips'/(r['key']+'.mp4')
        t,im,raw = decode(movie)
        assert abs(t[-1]-r['start']-10.)<1.e-5
        if r['variant'] in ('detenido','reanuda'):
            pre = im[t<=r['resume']+r['start']+1.e-7]
            if history is None:
                history = pre
            else:
                assert np.array_equal(history,pre)
                item['same'] = len(pre)
        rest = initial_frame(movie)
        save_track(folder/(r['key']+'.npz'),read(t,im,raw,rest))
        e = measure(t,im,raw,rest)[0]['47']
        item['cuts'] = {'10':{'47':e}}
        out.append(item)
    save(result,out)

if __name__=='__main__':
    names = sys.argv[1:] or list(BANK)
    pairs = []
    for name in names:
        folder,ids = BANK[name]
        (folder/'clips').mkdir(parents=True,exist_ok=True)
        digest = sha256(Path(__file__).read_bytes()).hexdigest()
        stamp = folder/'sello'
        if not stamp.exists():
            stamp.write_text(digest)
        assert stamp.read_text()==digest
        pairs.extend((name,i) for i in ids)
    start = time.monotonic()
    with ProcessPoolExecutor(int(os.getenv('NCPU','8'))) as pool:
        for i,_ in enumerate(pool.map(job,pairs),1):
            if i%8==0:
                print(i,round(time.monotonic()-start,1),flush=True)

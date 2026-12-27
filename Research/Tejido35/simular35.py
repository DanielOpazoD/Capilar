"""Bancos sintéticos con perturbaciones independientes de luz y de tejido."""
from concurrent.futures import ProcessPoolExecutor
from functools import partial
from hashlib import sha256
import json
import os
import subprocess
import sys
import time
import cv2 as cv
import numpy as np
from simular33 import motion,remaining,deficit,F
from simular34 import Light,design as design34
from extraer33 import BUILD

ROOT=BUILD/'r35'
LUZ={'luzForma':(810001,128),'luzPrueba':(820001,192)}
SETS={'forma':(710001,160),'elige':(720001,64),'ajusta':(730001,48),
      'examen':(740001,160),'reto':(750001,160),'focos':(760001,64),'destellos':(780001,280),**LUZ}
cv.setNumThreads(1)


def design(seed,bank):
    if bank in LUZ:
        test=bank=='luzPrueba'
        rng=np.random.default_rng([35201,seed])
        width=.22 if test else .18
        tint=rng.uniform(1.-width,1.+width,3).tolist()
        orbit=bool(test and rng.random()<.65)
        for row in design(seed,'focos'):
            # La exposición inicial intensa de doble se repite en el positivo b.
            if row['kind']=='b':
                row['spot']*=2.2
            yield dict(row,law='hermite' if test else 'rational',tint=tint,orbit=orbit)
        return
    if bank=='destellos':
        for row in design(seed,'reto'):
            if row['kind'] in ('foco','doble'):
                yield row
        return
    original=next(design34(seed,'prueba'))
    rng=np.random.default_rng([35001,seed])
    u=rng.uniform
    fps=original['fps']
    if original['width']==240 and seed%8==5:
        original['width']=144
    test=bank in ('examen','reto')
    stress=bank in ('reto','focos')
    mid=u(7.65,10.7)
    a=mid-u(.5,1.45)
    c=mid+u(.5,1.45)
    # El mismo prefijo de tejido hasta el nudo en las tres duraciones.
    # Intervalos que mantienen monótona la parametrización de la cola.
    knot=u(3.20,4.65)
    pivot=u(max(7.5,knot+3.),10.5)
    tint=np.ones(3)
    if rng.random()<.5 or stress:
        tint+=u(-.12,.12,3) if not test else u(-.18,.18,3)
    r=dict(original,length=int(u(21.5,23.3)*fps)/fps,
           knot=knot,pivot=pivot,law='hermite' if test else 'rational',
           sweep=u(.085,.285) if stress else u(.018,.16),
           strength=u(1.15,2.55),peak=u(.0,2.1) if stress else u(.2,9.0),
           radius=u(3.,8.) if stress else u(2.,6.8),duration=u(1.7,8.8),
           spot=u(.015,.28),pulse=u(-.06,.06),tint=tint.tolist(),
           drift=u(.16,.79),extent=u(2.5,10.),turn=u(.6,1.8),shift=u(-2.,2.),
           orbit=bool(test and rng.random()<.55),noise=400000000+2*seed)
    # Misma distribución de intensidad móvil en vídeos positivos y controles.
    # Los controles de reto añaden luces aún más difíciles.
    r['sweep']*=r.pop('strength') if stress else 1.
    r['strength']=1.
    n=bool(rng.integers(2))
    rows=[('rapido',u(.88,2.98),False,not n),('medio',u(3.,5.98),False,n),
          ('largo',u(6.,11.8),False,bool(rng.integers(2))),
          ('a',a,True,n),('b',mid,True,n),('c',c,True,n),
          ('sinFoco',mid,True,n),('ruido',mid,True,n)]
    if bank=='reto':
        rows=[('vecino',None,False,True)]
    rows.extend([('foco',None,False,False),('doble',None,False,True),('quieto',None,False,False)])
    for j,(kind,T,common,neighbor) in enumerate(rows):
        if bank=='focos' and kind not in ('rapido','largo','b','foco','doble'):
            continue
        row=dict(r,kind=kind,key=sha256(f'cap35/{seed}/{j}'.encode()).hexdigest()[:24],
                 T=T,common=common,neighbor=neighbor,replica=kind in ('sinFoco','ruido'))
        if kind in ('sinFoco','quieto','vecino'):
            row['sweep']=0.
        if kind in ('quieto','vecino'):
            row['spot']=0.
        if kind=='ruido':
            row['noise']+=1
        yield row


class Moving(Light):
    def light(self,r,t,w):
        ix,x,y,a,_=super().light(r,t,w)
        u=np.maximum(0.,t)
        angle=r['drift']*u+r['phase2']
        if r['orbit']:
            # Trayectoria y variación de luz no vistas al aprender.
            angle=angle+.45*np.sin(u*1.34)
            a*=.91+.09*np.cos(angle*2.)
        path=np.stack([r['extent']*np.sin(angle)+r['shift'],
                       .79*r['extent']*np.cos(r['turn']*angle)-r['shift']],1)
        return ix,x,y,a,path.astype(F)

    def profile(self,t,r):
        return deficit(t,r)

    def render(self,r,dest):
        h,w=self.d.shape[:2]
        fps=r['fps']
        rng=np.random.default_rng(r['noise'])
        t=np.arange(-round(r['start']*fps),round(r.get('length',15)*fps))/fps
        u=np.maximum(0.,t)
        pulse=np.clip((t+1.6)/.35,0,1)
        sig=(r['amp']*self.profile(t,r)*pulse).astype(F)
        other=(remaining(t,r['other'],1.24)*pulse*.94).astype(F)
        occ=np.clip(np.maximum((-1.67-t)/.39,t/r['release']),0,1)
        # El foco adicional surge con la retirada. Nunca se congela encendido en reposo.
        shine=(t>=0)*r['spot']*np.exp(-u/r['tau'])
        if r['kind'] in ('brillo','doble'):
            shine*=2.2
        if r['kind']=='nulo':
            shine*=0.
        shift=(motion(t,r)*w/90).astype(F)
        wb=(r['wb']*np.exp(-u/1.38)*(t>=0))[:,None]*np.array([.5,1.,1.24])
        gain=((1.+wb+r['flicker']*np.sin(2*np.pi*1.45*t+r['phase'])[:,None])*self.gain).astype(F)
        loc,xx,yy,brightness,trail=self.light(r,t,w)
        gain*=1.+(r['pulse']*(t>=0)*np.sin(.76*u+r['phase2']))[:,None]
        tint=np.asarray(r['tint'],dtype=F)
        scale=F(-.50/r['radius']**2)
        path=dest/(r['key']+'.mp4')
        cmd=['ffmpeg','-nostdin','-v','error','-y','-f','rawvideo','-pixel_format','rgb24',
             '-s',f'{w}x{h}','-r',str(fps),'-i','pipe:0','-an','-c:v','libx264',
             '-threads','1','-preset','veryfast','-crf',str(r['crf']),'-pix_fmt','yuv420p',str(path)]
        if 'length' in r:
            # En los contrastes finos un bloque futuro no debe alterar el prefijo H.264.
            cmd[-1:-1]=['-tune','zerolatency','-x264-params','bframes=0:rc-lookahead=0:mbtree=0:scenecut=0']
        # Tabular la respuesta del sensor en luz lineal a 16 bits para acelerar el render.
        lut=np.rint(255*np.linspace(0.,1.,65536)**(1./self.gamma)).astype('uint8')
        with subprocess.Popen(cmd,stdin=subprocess.PIPE) as proc:
            for k,sec in enumerate(t):
                rgb=self.rest.copy()
                flat=rgb.reshape(-1,3)
                for j,d,s in [(self.target,sig[k],F(shine[k])),(self.other,other[k],F(.10*(sec>=0)*np.exp(-u[k]/2.25)))]:
                    if (j==self.other and not r['neighbor']) or (not d and not s):
                        continue
                    ix,(b,c,e),shine_mask=self.layers[j]
                    flat[ix]+=d*(b+d*(c+d*e))+shine_mask*s
                if brightness[k]>0:
                    px,py=trail[k]
                    reflected=brightness[k]*np.exp(scale*((xx-px)**2+(yy-py)**2))
                    flat[loc]+=reflected[:,None]*tint
                if occ[k]<1.:
                    ix,color,shade=self.operator(occ[k])
                    rgb*=shade[:,:,None]
                    flat[ix]=color
                rgb=cv.GaussianBlur(rgb,(0,0),self.sigma)
                if sec>0.:
                    x,y=shift[k]
                    rgb=cv.warpAffine(rgb,np.array([[1,0,x],[0,1,y]],'f'),(w,h),borderMode=cv.BORDER_REPLICATE)
                rgb*=gain[k]
                rgb+=rng.standard_normal(rgb.shape,dtype=F)*F(self.noise)
                frame=lut[np.rint(rgb.clip(0.,1.)*65535).astype('uint16')]
                proc.stdin.write(frame.tobytes())
        if proc.returncode:
            raise RuntimeError(path)
        return dict(r,glove=self.glove,n=self.n,side=self.side,target=self.target,center=self.xy.tolist(),
                    sha256=sha256(path.read_bytes()).hexdigest())


def group(seed,bank,folder):
    rows=list(design(seed,bank))
    scene=Moving(rows[0])
    return [scene.render(r,folder) for r in rows]


def run(bank):
    first,n=SETS[bank]
    folder=ROOT/bank
    (folder/'clips').mkdir(parents=True,exist_ok=True)
    truth=folder/'truth.jsonl'
    completed=set()
    if truth.exists():
        completed={r['key'] for r in map(json.loads,truth.read_text().splitlines())}
    seeds=[i for i in range(first,first+n) if any(r['key'] not in completed for r in design(i,bank))]
    start=time.monotonic()
    with ProcessPoolExecutor(int(os.getenv('NCPU','8'))) as pool,truth.open('a') as f:
        for i,rows in enumerate(pool.map(partial(group,bank=bank,folder=folder/'clips'),seeds),1):
            for row in rows:
                if row['key'] not in completed:
                    print(json.dumps(row,allow_nan=False),file=f,flush=True)
            if i%8==0 or i==len(seeds):
                print(bank,i,len(seeds),round(time.monotonic()-start,1),flush=True)


if __name__=='__main__':
    for name in sys.argv[1:]:
        run(name)

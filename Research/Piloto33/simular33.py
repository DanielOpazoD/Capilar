"""Manos nuevas a resolución nativa. La etiqueta mide el déficit, no un canal RGB."""
from concurrent.futures import ProcessPoolExecutor
from functools import partial
from hashlib import sha256
import json
import os
from pathlib import Path
import subprocess
import sys
import time

import cv2 as cv
import numpy as np
from escena import palette,LIGHT
from fisica import rays,rotation,intersect,lighting,unit,remaining
from extraer33 import ROOT

F=np.float32
BANK={'aprende':(510001,288),'elige':(520001,96),'calibra':(530001,120),
      'examen':(540001,192),'reto':(550001,200),'lento':(560001,96),
      'contraste':(570001,168),'ajuste':(580001,48),'confirma':(590001,96)}


def deficit(t,r):
    u=np.maximum(0.,np.asarray(t))
    if r['T'] is None:
        return np.zeros_like(u)
    if r['common']:
        # Dos pulsos idénticos en la fase inicial, con separación solo después del nudo.
        k,p,T=r['knot'],r['pivot'],r['T']
        if r['kind']=='inicio':
            # Distinta velocidad inicial. La curva y la derivada se reúnen en k.
            u=u+.34*k*np.sin(np.pi*np.minimum(u/k,1.))**2/np.pi
        x=np.maximum(0.,u-k)/(T-k)
        slope=(T-k)/(p-k)
        if r['law']=='rational':
            v=slope*np.minimum(1.,x)/(1.+(slope-1.)*np.minimum(1.,x))+np.maximum(0.,x-1.)/slope
        else:
            v=x+(slope-1.)*x*np.maximum(1.-x,0.)**2
        return remaining(np.where(u<=k,u/p,k/p+(1.-k/p)*v),1.,r['shape'])
    return remaining(u,r['T'],r['shape'])


def motion(t,r):
    a=np.maximum(0.,np.asarray(t))
    phase=r['phase']
    w=r['move']*(1.-np.exp(-1.6*a))
    return np.stack([w*np.sin(1.29*a+phase),.55*w*np.sin(1.7*a-phase)],axis=-1)


def design(seed,bank):
    rng=np.random.default_rng(seed+1700000)
    high=seed%8==1 if bank!='examen' else seed%4==1
    # La geometría, el guante y la cadencia son independientes de la duración.
    fps=30 if high else int(rng.choice([20,24,30]))
    meta=dict(seed=seed,width=240 if high else 108,fps=fps,start=int(rng.integers(4*fps,5*fps))/fps,
              crf=int(rng.integers(16,28)),shape=float(rng.choice([0.,.75,1.,1.28,1.65])),
              knot=rng.uniform(1.75,2.6),pivot=rng.uniform(5.85,7.5),
              law='rational' if bank=='aprende' else 'hermite',phase=rng.uniform(-3.,3.),
              move=rng.uniform(.15,4.3),tau=rng.uniform(.65,5.2),amp=rng.uniform(.59,1.),
              spot=rng.uniform(.015,.22),other=rng.uniform(1.,9.8),release=rng.uniform(.23,.47),
              wb=rng.uniform(-.065,.065),flicker=rng.uniform(0.,.006))
    limits=[(.85,3.),(3.,5.95),(6.,7.95),(8.,9.85),(4.25,5.9),(8.,9.85)]
    if bank in ('lento','contraste','ajuste','confirma'):
        a=rng.uniform(8.,10.4)
        b=a+rng.uniform(.5,1.5)
        meta.update(shape=rng.uniform(.72,1.72),pivot=a+.45,knot=rng.uniform(4.,5.6),
                    length=rng.integers(14*fps,21*fps).item()/fps)
        curves=[('base',a),('tardia',b),('inicio',a)]
        if bank!='lento':
            if bank=='contraste':
                meta.update(pivot=a+rng.uniform(-.55,1.4),knot=rng.uniform(3.2,5.5))
            curves.extend([('ruido',a),('medio',float(rng.uniform(6.,7.99)))])
        for i,(kind,T) in enumerate(curves):
            yield dict(meta,key=sha256(f'e0/{seed}/{i}'.encode()).hexdigest()[:22],
                       kind=kind,T=T,common=kind!='medio',neighbor=bool(seed%2),replica=kind=='ruido',
                       noise=100000000+seed*2+int(kind=='ruido'))
        return
    rows=[]
    for i,(low,high) in enumerate(limits):
        rows.append((f't{i}',float(rng.uniform(low,high)),i>=4,bool((seed+(0 if i>=4 else i))%2)))
    if bank=='reto':
        rows=[]
    for name in ['nulo','vecino','brillo','doble']:
        if bank=='aprende' and name not in ('brillo','vecino'):
            continue
        rows.append((name,None,False,name in ('vecino','doble')))
    if bank in ('elige','examen'):
        rows.extend([rows[2],rows[5]])
    for i,(kind,T,common,other) in enumerate(rows):
        replica=i>=10
        # Mismo ruido para los dos finales de una pareja, distinto para las réplicas.
        stream=1 if replica else 0
        yield dict(meta,key=sha256(f'e0/{seed}/{i}'.encode()).hexdigest()[:22],
                   kind=kind,T=T,common=common,neighbor=other,replica=replica,
                   noise=100000000+seed*2+stream)


class Scene:
    def __init__(self,r):
        seed=r['seed']
        rng=np.random.default_rng(seed)
        u=rng.uniform
        d=self.d=rays(r['width'])
        h,w=d.shape[:2]
        self.glove=bool(rng.integers(2))
        self.side=int(rng.choice([-1,1]))
        self.n=3 if rng.random()<.3 else 2
        self.target,self.other=map(int,rng.choice(self.n,2,replace=False))
        self.depth=np.full((h,w),np.inf)
        self.owner=np.full((h,w),-1,'i1')
        self.rest=(u(.016,.083)*(1.+.56*d[:,:,0,None])*rng.uniform(.52,1.4,3)).astype(F)
        self.flash=np.zeros((h,w),dtype=F)
        z=u(122,154) if self.n==2 else u(160,186)
        x=u(-4,4) if self.n==2 else u(-1.5,1.5)
        step=u(16.9,20.2)
        y=u(-19,-6)
        roll=u(-7,7)
        pig=u(.029,.215)
        layers={}
        for j in range(self.n):
            center=np.array([x+(j-(self.n-1)/2)*step,y+u(-4.2,4.2),z+u(-4,4)])
            rot=rotation(u(-23,23),u(-14,14),roll+u(-4.,4.))
            dep,_,_,color,shine,_=palette(d,center,rot,pig,u(.82,.998),.037)
            ok=dep<self.depth
            ids=ok[np.isfinite(dep)]
            self.depth[ok]=dep[ok]
            self.owner[ok]=j
            self.rest[ok]=color[0,ids]
            self.flash[ok]=shine[ids]
            if j==self.target:
                self.point=center+rot@[0.,0.,-6.6]
                self.xy=self.point[:2]*270/self.point[2]+[44.5,79.5]
            if j in (self.target,self.other):
                layers[j]=(ok,color[1:,ids])
        self.layers={}
        for j,(region,coeff) in layers.items():
            idx=np.flatnonzero(region)
            ok=self.owner.ravel()[idx]==j
            self.layers[j]=(idx[ok],np.ascontiguousarray(coeff[:,ok]),self.flash.ravel()[idx[ok],None])
        self.axis=rotation(0,0,-self.side*u(70,105))
        self.off=np.array([u(-1.3,1.3),u(-1.8,1.8),-6.7])
        materials=[[.021,.19,.44],[.46,.48,.58],[.22,.08,.42],[.03,.29,.17]]
        self.color=materials[rng.integers(4)] if self.glove else np.array([.51,.24,.15])*u(.6,1.15)
        self.gain=(rng.uniform(.8,1.24,3)*u(.88,1.42)).astype(F)
        self.gamma=u(1.9,2.44)
        self.sigma=u(.55,1.02)*w/90
        self.noise=u(.002,.008)
        self.occlusion={}

    def operator(self,q):
        if q in self.occlusion:
            return self.occlusion[q]
        p=self.point+self.off+q*np.array([self.side*42,-3.,-9.])
        dep,xyz,n=intersect(self.d,p,self.axis,(8.7,10.5,6.7))
        ok=dep<self.depth
        diff,gloss,_=lighting(n[ok],-unit(self.d[ok]),LIGHT)
        rgb=diff[:,None]*self.color
        if not self.glove:
            a,b,c=xyz[ok].T
            nail=((a/5.7)**4+((b+1.8)/6.7)**4<1)&(c<0)
            rgb[nail]=diff[nail,None]*[.67,.36,.30]
        rgb+=.09*gloss[:,None]
        shade=1.-.43*cv.GaussianBlur(ok.astype(F),(0,0),self.d.shape[1]*.04)
        self.occlusion[q]=np.flatnonzero(ok),rgb.astype(F),shade
        return self.occlusion[q]

    def render(self,r,dest):
        h,w=self.d.shape[:2]
        fps=r['fps']
        rng=np.random.default_rng(r['noise'])
        t=np.arange(-round(r['start']*fps),round(r.get('length',15)*fps))/fps
        u=np.maximum(0.,t)
        pulse=np.clip((t+1.6)/.35,0,1)
        sig=(r['amp']*deficit(t,r)*pulse).astype(F)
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
    scene=Scene(rows[0])
    return [scene.render(r,folder) for r in rows]


def run(bank):
    first,n=BANK[bank]
    folder=ROOT/bank
    (folder/'clips').mkdir(parents=True,exist_ok=True)
    truth=folder/'truth.jsonl'
    completed=set()
    if truth.exists():
        completed={r['key'] for r in map(json.loads,truth.read_text().splitlines())}
    seeds=[i for i in range(first,first+n) if any(r['key'] not in completed for r in design(i,bank))]
    start=time.monotonic()
    with ProcessPoolExecutor(int(os.getenv('NCPU','10'))) as pool,truth.open('a') as f:
        for i,rows in enumerate(pool.map(partial(group,bank=bank,folder=folder/'clips'),seeds),1):
            for row in rows:
                if row['key'] not in completed:
                    print(json.dumps(row,allow_nan=False),file=f,flush=True)
            if i%8==0 or i==len(seeds):
                print(bank,i,len(seeds),round(time.monotonic()-start,1),flush=True)


if __name__=='__main__':
    for name in sys.argv[1:]:
        run(name)

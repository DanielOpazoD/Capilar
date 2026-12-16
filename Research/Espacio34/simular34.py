"""Familias nuevas. Dos trayectorias independientes para la luz y el tejido."""
from concurrent.futures import ProcessPoolExecutor
from functools import partial
from hashlib import sha256
import json
import os
import sys
import time
import subprocess
import cv2 as cv
import numpy as np

from simular33 import Scene,deficit,motion,remaining,F,design as design33
from extraer33 import BUILD
ROOT=BUILD/'r34'
SETS={'aula':(610001,160),'seleccion':(620001,72),'calibracion':(630001,96),
      'prueba':(640001,192),'desafio':(650001,168),'gemelos':(610001,160),
      'replica':(660001,128),'adversos':(670001,96)}


def design(seed,bank):
    if bank=='gemelos':
        for r in design(seed,'aula'):
            if r['T']:
                yield dict(r,key=sha256(('gemelo/'+r['key']).encode()).hexdigest()[:22],
                           twin=r['key'],noise=r['noise']+1)
        return
    src=next(design33(seed,'examen'))
    rng=np.random.default_rng(np.random.SeedSequence([34001,seed]))
    u=rng.uniform
    fps=src['fps']
    fine=bool(rng.integers(2))
    start=u(7.95,9.4) if fine else u(4.1,5.8)
    end=start+u(.5,1.5) if fine else u(8.05,10.35)
    src.update(shape=0. if rng.random()<.13 else u(.73,1.86),fine=fine,
               knot=u(3.7,5.3) if fine else u(1.85,2.90),
               pivot=u(8.1,10.4) if fine else u(5.8,7.55),law='rational' if bank=='aula' else 'hermite',
               length=int(u(14.3,17.1)*fps)/fps,amp=u(.52,.99),move=u(.2,4.65),
               sweep=u(.025,.135) if rng.random()<.72 else 0.,phase2=u(0.,6.28),radius=u(2.,6.),
               duration=u(1.5,8.),peak=u(.3,8.2),strength=u(.8,2.7),pulse=u(-.04,.04))
    times=(u(.78,2.97),u(3.,5.95),u(6.,7.93),u(.8,2.94) if rng.random()<.5 else u(8.,10.1),start,end)
    neighbors=list(rng.integers(2,size=5).astype(bool))
    rows=[(f't{j}',T,j>=4,bool(neighbors[min(j,4)])) for j,T in enumerate(times)]
    if bank in ('desafio','adversos'):
        rows=[]
        src.update(sweep=u(.06,.22),spot=u(.01,.31),pulse=u(-.07,.07),move=u(.2,5.2))
    for k in ('nulo','brillo','vecino','doble'):
        if bank=='aula' and k=='nulo':
            continue
        rows.append((k,None,False,k in ('vecino','doble')))
    if bank in ('seleccion','prueba','replica'):
        rows.extend([rows[2],rows[5]])
    for i,(k,T,common,neighbor) in enumerate(rows):
        rep=i>=10
        yield dict(src,key=sha256(f'capilar34/{seed}/{i}'.encode()).hexdigest()[:22],
                   kind=k,T=T,common=common,neighbor=neighbor,replica=rep,
                   noise=300000000+seed*2+int(rep))


class Light(Scene):
    """Brillo desplazado en coordenadas del dedo antes del movimiento de cámara."""
    def light(self,r,t,w):
        ix=self.layers[self.target][0]
        y,x=np.divmod(ix,w)
        x=(x+.5)*90/w-.5-self.xy[0]
        y=(y+.5)*90/w-.5-self.xy[1]
        u=np.maximum(t,0.)
        a=(t>=0)*r['sweep']*np.exp(-.5*((u-r['peak'])/r['duration'])**2)
        if r['kind']=='nulo':
            a*=0.
        if r['kind'] in ('doble','brillo'):
            a*=r['strength']
        path=np.stack([8.*np.sin(u*.48+r['phase2']),6.*np.cos(u*.87+r['phase2'])],1)
        return ix,x.astype(F),y.astype(F),a.astype(F),path.astype(F)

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
        loc,xx,yy,brightness,trail=self.light(r,t,w)
        gain*=1.+(r['pulse']*(t>=0)*np.sin(.76*u+r['phase2']))[:,None]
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
                    flat[loc]+=reflected[:,None]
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
    scene=Light(rows[0])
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

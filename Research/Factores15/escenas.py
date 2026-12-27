"""Simulador por factores independientes. Las etiquetas se escriben fuera de los MP4."""
import csv
import hashlib
import math
import os
import random
import sys
from concurrent.futures import ProcessPoolExecutor
from dataclasses import dataclass, replace
from pathlib import Path

import numpy as np

sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
from Research.Cobertura.evaluar import require
from Research.Curvas14.escenas import GLOVES, SITES
from Research.Identidad.generar import DECOYS, manos

FAMILIES=('simple','potencia','mixta','lognormal')
SEEDS={'prueba':2407000001,'replica':2507000001,'pares':2607000001,
       'largas':2707000001,'largas2':2807000001,'cruces':2907000001}


@dataclass(frozen=True)
class Take:
    seed:int
    site:str
    operator:str
    family:str
    duration:float
    recording:float
    rest:float
    lag:float
    kind:str='completo'
    crf:int=8
    gain:float=1.0
    patch:bool=False
    motion:float=0
    noise:float=0
    light:str='fija'
    spot:str='ninguno'
    rate:int=0
    variant:str='base'
    repeat:float=0
    bits:int=8
    no_response:bool=False
    no_operator:bool=False


def variants(base):
    """El orden se baraja antes de medir. No se atribuyen cambios entre pares a sujetos distintos."""
    for tag,delta in [('base',{}),('compresion',dict(crf=22)),('contraste',dict(gain=.60)),
                      ('textura',dict(patch=True)),('movimiento',dict(motion=.65)),
                      ('ruido',dict(noise=1.0)),('exposicion',dict(light='exposicion')),
                      ('balance',dict(light='balance')),('brillo_fijo',dict(spot='fijo')),
                      ('brillo_movil',dict(spot='movil'))]:
        yield replace(base,variant=tag,**delta)


def extra(name,first=None):
    """Desafío específico de tiempos largos o experimento cruzado sobre la misma base."""
    first=SEEDS[name] if first is None else first
    rng=random.Random(first)
    tasks=[]
    cross=name=='cruces'
    for i in range(32 if cross else 400):
        seed=first+i*8009
        family=FAMILIES[(i//4)%4] if cross else ('simple','mixta','simple','potencia','simple','lognormal')[(i//4)%6]
        site=rng.choice(SITES[i%2])
        operator=rng.choice(GLOVES) if (i//2)%2 else 'sin_guante'
        if cross:
            duration=(.8,1.5,2.5,3.5,4.5,5.5,6.5,7.5,8.5,9.5)[(i*7)%10]
        else:
            duration=5+(i//24)%5+rng.random()
        kind='completo'
        post=rng.uniform(21,27)
        if not cross and i>=240 and i<280:
            kind='corte'
            post=duration*rng.uniform(.55,.95)
        if i>=(24 if cross else 280):
            kind='control'
            family='control'
            duration=0
            post=rng.uniform(10,18)
            site=('sin_palidez','doble_flash')[i%2] if cross or i>=320 else DECOYS[(i//2)%len(DECOYS)]
        a=Take(seed,site,operator,family,duration,post,rng.uniform(1,2),rng.uniform(.025,.22),kind)
        if cross:
            for crf in (8,22):
                for noise in (0,1):
                    for spot in ('ninguno','movil'):
                        tasks.append(replace(a,crf=crf,noise=noise,spot=spot,
                            variant=f'crf{crf}_ruido{noise}_{spot}'))
            tasks.extend((replace(a,repeat=.12,variant='retencion_corta'),
                          replace(a,repeat=.40,variant='retencion_larga'),
                          replace(a,bits=6,variant='seis_bits')))
        else:
            spot='ninguno' if i<320 else ('fijo' if i<360 else 'movil')
            tasks.append(replace(a,crf=rng.choice((6,8,12)),gain=rng.choice((.9,1,1.2,1.5)),
                                 repeat=rng.choice((0,0,0,.12,.4)),spot=spot))
    rng.shuffle(tasks)
    return [(name,i,a) for i,a in enumerate(tasks)]


def plan(name,first=None):
    if name in ('largas','largas2','cruces'):
        return extra(name,first)
    first=SEEDS[name] if first is None else first
    rng=random.Random(first)
    tasks=[]
    index=0
    def take(site,glove,family,duration,kind='completo'):
        nonlocal index
        seed=first+index*8009
        index+=1
        record=rng.uniform(16,25)
        if kind=='corte':
            record=min(duration-.1,duration*rng.uniform(.5,.92))
        if kind=='control':
            record=rng.uniform(9,20)
        return Take(seed,site,rng.choice(GLOVES) if glove else 'sin_guante',
                    family,duration,record,rng.uniform(1,2),rng.uniform(.015,.28),kind)
    def diverse(base):
        # Los otros factores no dependen de la etiqueta de calidad del codificador.
        return replace(base,crf=rng.choice((6,8,12,20)),gain=rng.choice((.65,.9,1,1.20)),
            patch=rng.random()<.25,motion=rng.choice((0,0,.25,.65)),
            noise=rng.choice((0,0,.45,1)),light=rng.choice(('fija','fija','balance','exposicion')),
            rest=base.rest if rng.random()>.10 else 0)
    for i in range(10):
        for f,family in enumerate(FAMILIES):
            if name=='pares':
                n=(i+f)%2
                g=(i//2+f//2)%2
                scene=take(rng.choice(SITES[n]),g,family,rng.uniform(max(.5,i),i+1))
                tasks.extend(variants(scene))
                continue
            for j in range(12):
                n=j%2
                g=(j//2)%2
                base=take(rng.choice(SITES[n]),g,family,rng.uniform(max(.5,i),i+1))
                # Un reflejo puede coexistir con un retorno real.
                spot=rng.choice(('ninguno',)*8+('fijo','movil'))
                tasks.append(replace(diverse(base),spot=spot))
            for j in range(2):
                base=take(rng.choice(SITES[j]),(f+i+j)%2,family,rng.uniform(max(.5,i),i+1),'corte')
                tasks.append(diverse(base))
    if name!='pares':
        for j in range(240):
            if j<80:
                site=DECOYS[(j//2)%len(DECOYS)]
                spot='ninguno'
            else:
                site='doble_flash' if (j//2)%2 else 'sin_palidez'
                spot='movil' if j>=160 else 'fijo'
            tasks.append(replace(diverse(take(site,j%2,'control',0,'control')),spot=spot))
    rng.shuffle(tasks)
    require(len(tasks)==(400 if name=='pares' else 800),'Tamaño del lote')
    require(len({a.seed for a in tasks})==index,'Semillas repetidas')
    return [(name,i,t) for i,t in enumerate(tasks)]


class Camera:
    def __init__(self,take):
        self.take=take
        self.frame_rate=take.rate or None
        self.no_operator=take.no_operator
        self.pixels=hashlib.sha256()
        self.slot=None
        self.copies=0
        self.grain=np.random.default_rng(take.seed+41)
        rng=random.Random(take.seed+17)
        self.phase=rng.uniform(.03,.97)
        self.shape=rng.uniform(.85,1.85)
        self.beta=rng.uniform(1.05,3.3)
        self.mix=rng.uniform(.1,.27)
        self.ratio=rng.uniform(3,8)
        self.sigma=rng.uniform(.45,1.05)
        self.wave=rng.uniform(0,2*math.pi)
        self.start=rng.uniform(3,10)
        self.sign=rng.choice((-1,1))
        self.fade=rng.uniform(.8,4.0)
        self.stay=rng.uniform(.2,1.5)
        self.tint=np.array([rng.uniform(.20,1.0),1,rng.uniform(.74,1.12)],dtype='f')*rng.uniform(9,33)
        lo,hi=0.,100.
        for _ in range(60):
            mid=(lo+hi)/2
            if self.mixture(mid)>.1: lo=mid
            else: hi=mid
        self.scale=hi

    def mixture(self,x):
        return (1-self.mix)*math.exp(-x)+self.mix*math.exp(-x/self.ratio)

    def recovery(self,x):
        if x<=0: return 1.
        if self.take.family=='mixta':
            return self.mixture(x*self.scale)
        if self.take.family=='potencia':
            return (1+(10**(1/self.beta)-1)*x**self.shape)**(-self.beta)
        if self.take.family=='lognormal':
            # La app no ajusta esta familia. Supervivencia del tiempo de retorno
            # con el cuantil de 90 % en x = 1 por construcción.
            return .5*math.erfc((math.log(x)/self.sigma+1.2815515655446004)/math.sqrt(2))
        return 10**(-x**self.shape)

    def prepare(self,lag,gain,x,y,positive):
        a=self.take
        if a.no_response:
            require(a.kind=='control','Control sin respuesta')
            gain.fill(0)
        elif positive:
            gain*=a.gain
            if a.patch:
                gain*=1+.33*np.sin(5*x+1.5*y)[:,:,None]
        elif a.spot!='ninguno':
            gain.fill(0)
        if a.spot!='ninguno':
            # Parche variable sobre la superficie del mismo dedo. Se prepara
            # solo el rectángulo útil y nunca se pinta el dedo que lo cubre.
            iy,ix=np.nonzero((abs(x)<1)&(y>-.99)&(y<1.5))
            self.box=np.s_[iy.min():iy.max()+1,ix.min():ix.max()+1]
            self.x=x[self.box]
            self.y=y[self.box]
            self.mask=np.clip((1-self.x**2-np.minimum(self.y,0)**2)*15,0,1)
        return a.lag,gain

    def illuminate(self,image,t,q):
        if self.take.spot=='ninguno' or q<-.15: return
        offset=.48*math.sin(2.7*q+self.wave) if self.take.spot=='movil' else 0
        v=math.exp(-math.log(10)*max(0,q-self.stay)/self.fade)
        if v<.0001: return
        patch=np.exp(-1.6*((self.x-offset)**2+(self.y-.10)**2))*self.mask
        image[self.box]+=(v*patch)[:,:,None]*self.tint

    def capture(self,image,t):
        a=self.take
        u=math.sin(1.3*t+self.wave)
        v=math.tanh((t-self.start)/2.2)*self.sign
        if a.motion:
            matrix=np.float32([[1,0,a.motion*u],[0,1,a.motion*v]])
            image=manos.cv.warpAffine(image,matrix,(image.shape[1],image.shape[0]),
                                      borderMode=manos.cv.BORDER_REPLICATE)
        if a.light=='exposicion':
            image*=1+.026*v+.007*u
        elif a.light=='balance':
            image*=np.array([1+.022*v,1+.006*u,1-.017*v],dtype='f')
        if a.noise:
            image+=self.grain.standard_normal((*image.shape[:2],1),dtype=np.float32)*a.noise
        if a.bits<8:
            step=255/((1<<a.bits)-1)
            image=np.rint(image/step)*step
        return image

    def encoding(self,hz,_):
        return ['-crf',str(self.take.crf),'-g',str(max(1,hz//2))]

    def extra_encodings(self,hz):
        return [(path,['-crf',str(crf),'-g',str(max(1,hz//2))]) for path,crf in self.extra]

    def digital(self,pixels,t,q):
        # Repetir la imagen completa después de la salida, sin tocar las marcas
        # de tiempo ni el reloj de la escena. El MP4 conserva su cadencia nominal.
        if self.take.repeat and q>=.5:
            slot=math.floor((q-.5)/self.take.repeat)
            if self.slot==slot:
                self.copies+=1
                return self.previous
            self.slot=slot
            self.previous=pixels
        return pixels

    def observe_pixels(self,pixels):
        self.pixels.update(pixels)


def render(task,extra=(),camera_type=Camera):
    name,i,a=task
    camera=camera_type(a)
    camera.extra=extra
    observed=a.kind!='control'
    if observed:
        require(abs(camera.recovery(1)-.10)<1e-8 and camera.recovery(.99)>.1>camera.recovery(1.01),'Curva')
    row=manos.render((name,i,a.site,a.seed,a.operator,not a.rest),
        duration=a.duration if observed else None,tail=0,stress=camera,
        recording=a.recording,rest_time=a.rest or None)
    if a.no_response:
        row.update(expected=0,t90='')
    require(bool(row['expected'])==observed and (not observed or row['t90']==a.duration),'Etiqueta')
    return dict(row,phase=camera.phase,operador_visible=int(not a.no_operator),
                power=camera.shape if a.family in ('potencia','simple') else '',
                beta=camera.beta if a.family=='potencia' else '',
                sigma=camera.sigma if a.family=='lognormal' else '',
                mezcla=camera.mix if a.family=='mixta' else '',
                razon=camera.ratio if a.family=='mixta' else '',
                t90_continuo=a.duration if observed else '',
                t90_visible=a.duration-(1-camera.phase)/row['fps'] if observed else '',
                registro=a.kind,familia=a.family,luz=a.light,
                calidad='crf'+str(a.crf),variante=a.variant,ruido=a.noise,
                movimiento=a.motion,brillo=a.spot,ganancia=a.gain,textura=int(a.patch),
                grabado=a.recording,retencion=a.repeat,bits=a.bits,copias=camera.copies,
                sha_rgb=camera.pixels.hexdigest())


def bundle(tasks,share=True):
    """Un solo render RGB por entrada del codificador, conservando ID y semilla."""
    grouped={}
    for name,i,a in tasks:
        key=(name,replace(a,variant='',crf=8)) if share else (name,i)
        grouped.setdefault(key,[]).append((name,i,a))
    return list(grouped.values())


def render_group(tasks):
    name,i,a=tasks[0]
    for group,j,b in tasks[1:]:
        require(name==group and a==replace(b,variant=a.variant,crf=a.crf),'Render no compartible')
    extra=[(Path('build',group,f'{j:04d}.mp4'),b.crf) for group,j,b in tasks[1:]]
    row=render(tasks[0],extra)
    return [dict(row,id=f'{j:04d}',variante=b.variant,calidad='crf'+str(b.crf)) for _,j,b in tasks]


def generate(name,tasks,share=True):
    require(tasks and all(g==name and i==j for j,(g,i,_) in enumerate(tasks)),'Numeración del lote')
    Path('build',name).mkdir(parents=True,exist_ok=False)
    with ProcessPoolExecutor(int(os.getenv('THREADS','6'))) as pool:
        rows=[]
        for group in pool.map(render_group,bundle(tasks,share)):
            rows.extend(group)
            if len(rows)%100==0:print(name,len(rows),flush=True)
    rows.sort(key=lambda r:int(r['id']))
    with Path('build',name+'.csv').open('x',newline='') as stream:
        w=csv.DictWriter(stream,fieldnames=rows[0])
        w.writeheader()
        w.writerows(rows)
    return rows


if __name__=='__main__':
    generate(sys.argv[1],plan(sys.argv[1]),share=os.environ.get('COMPARTIR_RGB','1')=='1')

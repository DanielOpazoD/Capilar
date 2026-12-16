"""Laboratorio temporal 25. Perspectiva en mm, luz lineal y tiempos en s."""
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from hashlib import sha256
import json
import sys
import subprocess
import cv2 as cv
import numpy as np
from escena import Scene, palette
from fisica import unit, rotation, remaining
from banco24 import Sensor

cv.setNumThreads(1)
F = np.float32
SETS = {'aprender':(25000,96),'piloto':(25001,12),'calibrar':(25002,60),'prueba':(25003,60),'replica':(25004,48)}
# ley especular, traslación y giro de paciente, control sin cambio sanguíneo
VARIANTS = {'quieto':('lento',False,False),'limpio':('no',True,False),
    'rapido':('rapido',True,False),'mitad':('mitad',True,False),
    'coincide':('igual',True,False),'doble':('doble',True,False),
    'lento':('lento',True,False),'mixto':('mixto',True,False),
    'nulo':('no',True,True),'nuloLento':('lento',True,True),
    'nuloMixto':('mixto',True,True),'nuloIgual':('igual',True,True)}


def design(split):
    seed,n = SETS[split]
    rng = np.random.default_rng(seed)
    duration = np.linspace(.93,7.4,n)+rng.uniform(-.05,.05,n)
    rng.shuffle(duration)
    for i in range(n):
        cfg = dict(seed=int(rng.integers(1,2**31)),yaw=float(rng.uniform(-35,35)),
                   pitch=float(rng.uniform(-10,10)),roll=float(rng.uniform(-5,5)),
                   pigment=float(rng.uniform(.025,.19)),sat=float(rng.uniform(.79,.99)),
                   neighbor=i%2==1,glove=(i//2)%2==0,
                   shape=float(rng.choice([1.,.85,1.65,0.])),t90=float(duration[i]),
                   fps=int(rng.choice([20,24,30])))
        source = dict(level=float(rng.uniform(.19,.63)),x=float(rng.uniform(-.48,.48)),
                   y=float(rng.uniform(-.45,.05)),rough=float(rng.uniform(.10,.22)),
                   release=int(rng.integers(55,69)),phase=float(rng.uniform(-3,3)),
                   tint=float(rng.uniform(-.1,.1)),wash=float(rng.uniform(-.14,.15)),
                   shift=float(rng.uniform(.85,2.65)),turn=float(rng.uniform(4,12)))
        profile = ('fija','auto','calida','desconocida')[(i+i//4)%4]
        # En la réplica se cambia la curva angular del haz primario.
        for name,(law,moving,control) in VARIANTS.items():
            if split=='aprender' and name not in ('lento',('mixto','rapido','coincide','limpio','doble')[i%5],('nuloMixto','nuloIgual','nuloLento')[i%3]):
                continue
            if split=='calibrar' and name!=list(VARIANTS)[1+i%7]:
                continue
            yield dict(key=sha256(f't25/{seed}/{i}/{name}'.encode()).hexdigest()[:18],
                       group=i,variant=name,cfg=cfg,source=source,camera=profile,law=law,
                       moving=moving,control=control,alternate=split=='replica')


def pose(t,row):
    c,s = row['cfg'],row['source']
    h = np.array([-5.8 if c['neighbor'] else 0.,-12.,127.])
    p = s['phase']
    u = max(t,0.)
    ramp = (1-np.exp(-u/.38))*np.exp(-u/4)*np.clip(9-u,0,1)*row['moving']
    wave = ramp*np.sin(2.4*u+p)
    second = ramp*np.sin(1.37*u-p)
    h += s['shift']*np.array([wave,.59*second,.38*wave])
    angles = [c['yaw']+s['turn']*wave,c['pitch']+3*second,c['roll']+3.3*second]
    return h,rotation(*angles)


def surface(scene,row,t):
    c,s = row['cfg'],row['source']
    h,rot = pose(t,row)
    # Se conserva el fondo y el vecino. Cada nueva pose se vuelve a intersectar en 3D.
    dep,_,normals,coeff,_,_ = palette(scene.d,h,rot,c['pigment'],c['sat'],.037)
    mask = np.isfinite(dep)
    n,v = normals[mask],-unit(scene.d[mask])
    center = h+rot@[0,0,-6.6]
    xy = [45,80]+270*center[:2]/center[2]
    def gloss(lx,ly,rough):
        half = unit(v+unit(np.array([lx,ly,-1.])))
        q = (1-np.clip((n*half).sum(axis=1),0,1))/rough**2
        return np.exp(-q**.78) if row['alternate'] else (1+.5*q)**-2
    delta = .18*np.sin(1.8*max(t,0))*np.exp(-max(t,0)/5)
    one = gloss(s['x']+delta,s['y'],s['rough'])
    two = gloss(-s['x']-.35*delta,-.24,s['rough']*.72)
    layers = np.zeros((6,*mask.shape,3),F)
    layers[0] = scene.base
    layers[:4,mask] = coeff
    layers[4,mask] = s['level']*one[:,None]*[1+s['tint'],1,1-s['tint']]
    layers[5,mask] = .57*s['level']*two[:,None]*[1.12,.98,.91]
    return layers,xy


def envelopes(t,row):
    c = row['cfg']
    u = max(0,t)
    b = float(remaining(u,c['t90'],c['shape']))*np.clip((t+1.5)/.32,0,1)
    if row['control']:
        b = 0.
    law = row['law']
    durations = dict(rapido=1.1,mitad=c['t90']/2,igual=c['t90'],doble=c['t90']*2,lento=7.2)
    if law=='mixto':
        return b,(1+9*(u/6.8)**1.7)**-1,10**(-(u/3.5)**1.6)
    return b,10**(-u/durations[law]) if law in durations else 0.,0.


def render_group(job):
    folder,rows = job
    r = rows[0]
    c,s = r['cfg'],r['source']
    fps = c['fps']
    scene = Scene(w=108,auto=False,**c)
    initial,xy0 = surface(scene,r,0)
    root = scene.rgb[0].copy()
    # K fotogramas entre reconstrucciones. Interpolación de radiancia en el sensor.
    step = max(1,round(.13*fps))
    prev,after = initial,initial
    pos0,pos1 = xy0,xy0
    sensors,procs = [],[]
    for row in rows:
        camera = Sensor(row['camera'],fps,c['seed']+1)
        sensors.append(camera)
        target = folder/(row['key']+'.mp4')
        args = ['ffmpeg','-nostdin','-v','error','-y','-f','rawvideo','-pixel_format','rgb24',
                '-s','108x192','-r',str(fps),'-i','pipe:0','-an','-c:v','libx264','-threads','1',
                '-preset','veryfast','-crf',str(camera.crf),'-pix_fmt','yuv420p',str(target)]
        procs.append(subprocess.Popen(args,stdin=subprocess.PIPE))
        row.update(onset=s['release']/fps,truthXY=[])
    try:
        for j in range(-s['release'],15*fps):
            t = j/fps
            if j>=0 and j%step==0:
                prev,pos0 = after,pos1
                after,pos1 = surface(scene,r,t+step/fps) if t<9 else (initial,xy0)
            alpha = F(j%step/step)
            layers = prev+(after-prev)*alpha if 0<t<9.3 else initial
            moving_xy = pos0+(pos1-pos0)*alpha
            gain = (1+s['wash']*np.exp(-max(t,0)/1.7)*
                    np.array([1.,.8,1.25],F)).astype(F)
            for row,cam,proc in zip(rows,sensors,procs):
                b,g,h = map(F,envelopes(t,row))
                if j>=0:
                    xy = moving_xy if row['moving'] else xy0
                    row['truthXY'].append(xy.round(4).tolist())
                if t<0:
                    scene.rgb[0] = root+g*initial[4,scene.active]+h*initial[5,scene.active]
                    # Antes de la retirada la zona está tapada. En controles se anula
                    # también el blanqueamiento en la periferia.
                    saved = scene.rgb
                    if row['control']:
                        scene.rgb = saved.copy()
                        scene.rgb[1:] = 0
                    _,light,_ = scene.render(t,True)
                    scene.rgb = saved
                else:
                    a,l,m,n,first,second = layers if row['moving'] else initial
                    out = a+b*(l+b*(m+b*n))+g*first+h*second
                    if t<.32:
                        from escena import occluder
                        x,y,z = scene.contact
                        u = t/.32
                        dep,col = occluder(scene.d,not scene.glove,x+33*u,y-3*u,z-6.7-7*u)
                        mask = dep<scene.depth
                        out *= (1-.43*cv.GaussianBlur(mask.astype(F),(0,0),scene.w*.042))[...,None]
                        out[mask] = col[mask[np.isfinite(dep)]]
                    light = cv.GaussianBlur(out,(0,0),.48)
                proc.stdin.write(cam.frame(light*gain).tobytes())
    finally:
        for proc in procs:
            proc.stdin.close()
        if any([proc.wait() for proc in procs]):
            raise RuntimeError('Falló el codificador')
    for row in rows:
        row['hash'] = sha256((folder/(row['key']+'.mp4')).read_bytes()).hexdigest()
    return rows


if __name__=='__main__':
    dest,split = Path(sys.argv[1]),sys.argv[2]
    clips = dest/split/'clips'
    clips.mkdir(parents=True,exist_ok=False)
    groups = {}
    for row in design(split):
        groups.setdefault((row['group'],row['moving']),[]).append(row)
    with ProcessPoolExecutor(5) as pool,(clips.parent/'truth.jsonl').open('x') as f:
        for batch in pool.map(render_group,((clips,rows) for rows in groups.values())):
            for row in batch:
                print(json.dumps(row),file=f,flush=True)

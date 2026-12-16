"""Simulador de contraste. No se importa desde el lector."""
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from hashlib import sha256
import subprocess
import sys
import json
import numpy as np
import cv2 as cv
from escena import Scene
from fisica import adapt, target, encode, unit, rotation

cv.setNumThreads(1)
F = np.float32
SEEDS = {'piloto':(248501,12),'calibracion':(248502,72),'prueba':(248503,72)}
PROFILES = ('fija','auto','calida','desconocida')
DURATIONS = (.95,1.8,3.,4.,5.5,7.)
CASES = {
    'limpia':(0,False,None),'rapido':(0,False,1.1),'igual':(0,False,0),
    'lento':(0,False,7.2),'auto':(1,False,0),'calida':(2,False,0),
    'desconocida':(3,False,0),'brillo':(0,True,0),'brilloAuto':(1,True,0),
    'brilloCalido':(2,True,0),'brilloNuevo':(3,True,0),'sinCambio':(1,True,None)
}


def design(split):
    seed, count = SEEDS[split]
    rng = np.random.default_rng(seed)
    for i in range(count):
        # La semilla controla la escena, se comparte entre las cámaras.
        cfg = dict(seed=int(rng.integers(1,2**31)),yaw=float(rng.uniform(-44,44)),
                   pitch=float(rng.uniform(-14,14)),roll=float(rng.uniform(-8,8)),
                   pigment=float(rng.uniform(.022,.21)),sat=float(rng.uniform(.78,.98)),
                   neighbor=bool((i+i//6)%2),glove=bool((i//2)%2),
                   shape=(1.,.85,1.7,0.)[(i//6+i)%4],t90=DURATIONS[i%6],
                   fps=(20,24,30)[(i+i//6)%3])
        params = dict(intensity=float(rng.uniform(.14,.65)),
                      lx=float(rng.uniform(-.58,.58)),ly=float(rng.uniform(-.5,.13)),
                      rough=float(rng.uniform(.095,.24)),release=int(rng.integers(50,68)),
                      tint=float(rng.uniform(-.09,.09)),shift=float(rng.uniform(-.08,.08)))
        for label,(camera,control,gloss) in CASES.items():
            if split=='calibracion' and label!=('igual','auto','calida')[i%3]:
                continue
            key = sha256(f'24-{seed}-{i}-{label}'.encode()).hexdigest()[:18]
            yield dict(group=i,key=key,condition=label,camera=PROFILES[camera],cfg=dict(cfg,control=control),
                       light=dict(params,law='racional' if split=='prueba' else 'gauss',
                                  duration=cfg['t90'] if gloss==0 else gloss))


def lobe(scene, light):
    """Distribución de brillo en el espacio de normales. Ley distinta en prueba."""
    n = scene.n[scene.active]
    v = -unit(scene.d[scene.active])
    h = unit(v+unit(np.array([light['lx'],light['ly'],-1.])))
    q = (1-np.clip(np.sum(n*h,axis=1),0.,1.))/light['rough']**2
    spec = (1+.5*q)**-2 if light['law']=='racional' else np.exp(-q)
    tint = light['tint']
    return (light['intensity']*spec[:,None]*[1+tint,1,1-tint]).astype(F)


class Sensor:
    def __init__(self,profile,fps,seed):
        self.profile,self.fps = profile,fps
        self.rng = np.random.default_rng(seed)
        self.gain = np.ones(3,F)
        self.crf = dict(fija=19,auto=19,calida=26,desconocida=23)[profile]

    def frame(self,radiance):
        p = self.profile
        if p!='fija':
            goal = target(np.array(cv.mean(radiance)[:3]))
            tau = {'auto':.59,'calida':.26,'desconocida':1.05}[p]
            self.gain = adapt(self.gain,goal,1/self.fps,tau).astype(F)
        s = radiance*self.gain
        if p=='calida':
            s *= np.array([1.13,.91,.79],F)
        if p=='desconocida':
            # Hombro suave y mezcla de canales, ausentes en el entrenamiento.
            s = cv.transform(s,np.array([[.92,.055,.025],[.06,.88,.06],[.02,.09,.89]],F))
            s = 1.27*s/(1+.72*s)
        electrons = 2600 if p=='calida' else 4600
        s += self.rng.standard_normal(s.shape,dtype=F)*np.sqrt(s/electrons+2.e-6)
        gamma = {'calida':1.85,'desconocida':2.55}.get(p,0)
        return np.rint(255*encode(s,gamma)).astype('uint8')


def generate(job):
    folder,row = job
    path = folder/(row['key']+'.mp4')
    cfg,light = row['cfg'],row['light']
    fps = cfg['fps']
    scene = Scene(w=108,auto=False,**cfg)
    sensor = Sensor(row['camera'],fps,cfg['seed']+1)
    delta = lobe(scene,light)
    a = scene.rgb[0].copy()
    # El operador, su sombra y la óptica se aplican después de añadir el brillo.
    command = ['ffmpeg','-nostdin','-v','error','-y','-f','rawvideo','-pixel_format','rgb24',
               '-s','108x192','-r',str(fps),'-i','pipe:0','-an','-c:v','libx264','-threads','1',
               '-preset','veryfast','-crf',str(sensor.crf),'-pix_fmt','yuv420p',str(path)]
    with subprocess.Popen(command,stdin=subprocess.PIPE) as process:
        for j in range(light['release']+15*fps):
            t = (j-light['release'])/fps
            d = light['duration']
            if d:
                scene.rgb[0] = a+delta*F(10**(-max(0,t)/d))
            _, optical, _ = scene.render(t,True)
            optical *= F(1+light['shift']*np.exp(-max(0,t)/1.4))
            process.stdin.write(sensor.frame(optical).tobytes())
    if process.returncode:
        raise RuntimeError(path)
    row.update(hash=sha256(path.read_bytes()).hexdigest(),onset=light['release']/fps,
               center=([45,80]+270*scene.contact[:2]/scene.contact[2]).tolist())
    return row


if __name__=='__main__':
    dest, split = Path(sys.argv[1]),sys.argv[2]
    clips = dest/split/'clips'
    clips.mkdir(parents=True,exist_ok=False)
    with ProcessPoolExecutor(8) as pool, (clips.parent/'truth.jsonl').open('x') as f:
        for i,row in enumerate(pool.map(generate,((clips,r) for r in design(split))),1):
            print(json.dumps(row),file=f,flush=True)
            if i%48==0:
                print(i,flush=True)

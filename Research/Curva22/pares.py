"""Intervenciones emparejadas sobre la misma geometría, paciente simulado y cámara."""
from pathlib import Path
import sys,os,random,math,hashlib,json
from concurrent.futures import ProcessPoolExecutor
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
from Research.Factores15.escenas import Camera, Take, render, FAMILIES
VARIANTS=('base','exposicion','temblor','vecino','gradiente','destello','sin_respuesta','luz_equivalente','mas_lento')
class Intervention(Camera):
    def prepare(self,lag,gain,x,y,positive):
        lag,gain=super().prepare(lag,gain,x,y,positive)
        self.neighbor_pulse=self.take.variant=='vecino'
        self.patch=gain.copy()
        self.left=np.clip(.5-2*x,0,1)[:,:,None]
        if self.take.variant in ('destello','sin_respuesta','luz_equivalente','gradiente'):
            gain=np.zeros_like(gain)
        return lag,gain

    def illuminate(self,image,t,q):
        if t<self.take.rest:return
        kind=self.take.variant
        if kind not in ('destello','luz_equivalente','gradiente'):return
        u=max(0,q)/self.take.duration
        if kind=='gradiente':
            image+=self.patch*(self.left*self.recovery(u/.65)+(1-self.left)*self.recovery(u/1.35))
        elif kind=='destello':
            # Reflejo aproximadamente neutro, localizado y con la misma ley temporal.
            image+=self.patch[:,:,1:2]*self.recovery(u)
        else:
            # Luz externa coloreada construida para producir exactamente las mismas observaciones.
            image+=self.patch*self.recovery(u)

def job(args):
    i,j,v,init=args
    seed=init+8009*i
    k=i%4
    duration=(1.4,3.2,5.2,7.8)[(i//4)%4]*(1.35 if v=='mas_lento' else 1)
    t=Take(seed,('vecino','dedo_derecha','tres_dedos','doble_campo')[(i//16+k)%4],
           'sin_guante' if i<16 else ['azul','negro','gris','blanco'][k],FAMILIES[k],duration,
           17,1.4,.12,crf=7,variant=v,motion=2.5 if v=='temblor' else 0,
           light='exposicion' if v=='exposicion' else 'fija')
    row=render(('pares',j,t),camera_type=Intervention)
    return dict(id=row['id'],scene=i,variant=v,sha=row['sha_rgb'],finger=t.site,
       operator=t.operator,family=t.family,fps=row['fps'],start=math.ceil(row['fps']*row['release'])/row['fps'],
       target_x=(row['x']+row['speed'])*(90/162),target_y=(row['y']+row['speedY'])*(160/288),
       radius=row['r']*(90/162),target=row['t90_visible'] if v not in ('luz_equivalente','destello','sin_respuesta','gradiente') else None)

if __name__=='__main__':
    init=int(sys.argv[1]) if len(sys.argv)>1 else 4191000041
    ids=list(range(len(VARIANTS)*32));random.Random(221).shuffle(ids)
    tasks=[(i,ids[len(VARIANTS)*i+j],v,init) for i in range(32) for j,v in enumerate(VARIANTS)]
    Path('build/pares').mkdir(parents=True,exist_ok=False)
    with ProcessPoolExecutor(int(os.getenv('THREADS','5'))) as pool:
        rows=list(pool.map(job,tasks))
    for i in range(32):
        d={l['variant']:l['sha'] for l in rows if l['scene']==i}
        assert d['base']==d['luz_equivalente'] and len(set(d.values()))==len(VARIANTS)-1
    Path('pares.json').write_text(json.dumps(rows))

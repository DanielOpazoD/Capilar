"""Segundo lote sin inspección previa. Cambian semillas, colas y deriva."""
import csv
from pathlib import Path
import math
from concurrent.futures import ProcessPoolExecutor
import os
import adversos as simulator

class Mixed(simulator.Stress):
    def __init__(self,seed,part,slow):
        super().__init__(seed)
        self.part,self.slow=part,slow
        lo,hi=0.,50.
        for _ in range(70):
            mid=(lo+hi)/2
            if self.mix(mid)>.1: lo=mid
            else: hi=mid
        self.rate=hi
        assert abs(self.recovery(1)-.10)<1e-9
    def mix(self,x):
        return (1-self.part)*math.exp(-x)+self.part*math.exp(-x/self.slow)
    def recovery(self,x):
        return self.mix(x*self.rate)

def render(job):
    i,scene,kind,look,target,seconds,mode,part,slow=job
    seed=280560773+scene*8837
    model=Mixed(seed,part,slow)
    model.sign=1 if (scene//2)%2 else -1
    args=('confirmacion',i,kind,seed,look,scene%4==1)
    row=simulator.manos.render(args,duration=target,tail=0,recording=seconds,
                               stress=model)
    return dict(row,ccw=0,serie=mode,phase=model.phase,pair=scene,
                fraccion=part,escala=slow,deriva=model.sign)

def main():
    base=Path('build')
    (base/'confirmacion').mkdir(parents=True,exist_ok=False)
    tasks=[]
    looks=['sin_guante','azul','gris','blanco','negro']
    for j,t in enumerate([1.,2.,3.,4.,5.]):
        for k,kind in enumerate(['basal','tres_dedos','dedo_derecha','retirada_gradual']):
            for i,(part,slow) in enumerate([(.12,4.),(.22,6.)]):
                for look in looks:
                    for end,mode in [(t,'corto'),(10 if t<5 else 15,'largo')]:
                        tasks.append((len(tasks),8*j+2*k+i,kind,look,t,end,mode,part,slow))
    for j in range(4):
        for k,kind in enumerate(['sin_palidez','flash_color','doble_flash','desincronizado',
                                 'doble_asimetrico','vecino_cambia','otro_dedo','luz_puntual']):
            for look in looks:
                tasks.append((len(tasks),40+8*j+k,kind,look,None,3+j,'control',.12,4.))
    with ProcessPoolExecutor(int(os.environ.get('THREADS',5))) as pool:
        rows=list(pool.map(render,tasks))
    assert len(rows)==560
    with (base/'confirmacion.csv').open('w',newline='') as f:
        out=csv.DictWriter(f,fieldnames=rows[0])
        out.writeheader()
        out.writerows(rows)
if __name__=='__main__':
    main()

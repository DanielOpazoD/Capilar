"""Control técnico pareado del contraste. No se mezcla con el lote principal."""
from concurrent.futures import ProcessPoolExecutor
import csv
import os
from pathlib import Path
import sys
import numpy as np

sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
from Research.Identidad.generar import Escena, manos


class Contrast(Escena):
    def prepare(self,lag,gain,x,y,positive):
        lag,gain=super().prepare(lag,gain,x,y,positive)
        # Cambia la amplitud local, nunca el tiempo de recuperación.
        if self.uneven:
            gain *= 1+.40*np.tanh(5*x)[:,:,None]
        return lag,gain


def render(i):
    j=i//2
    seed=1102063822+983*j
    group='contraste'
    effect=Contrast(seed,'simple','fija',False,False)
    effect.uneven=bool(i%2)
    effect.shape=1.45
    effect.lag=.04+.025*(j%5)
    effect.encoding=lambda hz,_:['-crf','10','-g',str(max(1,hz//2))]
    args=(group,i,('basal','vecino','tres_dedos','dedo_derecha')[j%4],seed,
          ('sin_guante','azul','sin_guante','gris')[(j+j//4)%4],False)
    row=manos.render(args,duration=(1.,1.5,2.,2.5,3.,4.)[j//8],tail=0,stress=effect,
                     recording=15,rest_time=1.5)
    return dict(row,phase=effect.phase,desigual=i%2)


if __name__=='__main__':
    folder=Path('build/contraste')
    folder.mkdir(exist_ok=False,parents=True)
    with ProcessPoolExecutor(int(os.getenv('THREADS',4))) as pool:
        rows=list(pool.map(render,range(96)))
    with Path('build/contraste.csv').open('w',newline='') as out:
        writer=csv.DictWriter(out,fieldnames=rows[0])
        writer.writeheader()
        writer.writerows(rows)

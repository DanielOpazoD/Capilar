"""Dos poblaciones nuevas, generadas antes de abrir los resultados."""
from pathlib import Path
import sys,os
sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
from Research.Local21.generar import scenes,generate,copy,ThreadPoolExecutor
from Research.Factores15.escenas import plan
SEEDS=(4121000041,4131000041)
def design(seed):
    if seed==SEEDS[0]:return list(scenes(seed))
    if seed!=SEEDS[1]:raise ValueError('Semilla desconocida')
    return [('original',i,t) for _,i,t in plan('prueba',seed)]
if __name__=='__main__':
    seed=int(sys.argv[1])
    generate('original',design(seed))
    if seed==SEEDS[0]:
        for f in ['hevc','h264']:Path('build',f).mkdir()
        with ThreadPoolExecutor(4) as pool:list(pool.map(copy,range(0,800,4)))

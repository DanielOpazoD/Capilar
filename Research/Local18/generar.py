"""Diez lotes ajenos a la selección de umbrales. Ejecutar en un directorio nuevo."""
import sys
from dataclasses import replace
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
from Research.Factores15.escenas import plan, generate, require

SEEDS = {'lenta_a': 3601000041, 'lenta_b': 3611000041, 'general': 3621000041}

SEEDS.update({'lenta_'+c: 3631000041+i*10000000 for i,c in enumerate('cdefghi')})

def stress(t):
    # Perturbación fija, también aplicada a cortes y controles.
    return replace(t, crf=18, motion=.35, noise=.6, variant='camara')

def batch(name):
    return [(name,i,stress(t) if name in {'lenta_g','lenta_h','lenta_i'} else t) for _,i,t in plan('prueba' if name=='general' else 'largas', SEEDS[name])]

if __name__ == '__main__':
    selected = set(sys.argv[1:]) or set(SEEDS)
    require(selected <= SEEDS.keys(), 'Lote desconocido')
    seen = set()
    for name in SEEDS:
        jobs = batch(name)
        seeds = {t.seed for _,_,t in jobs}
        require(len(seeds) == len(jobs) and seen.isdisjoint(seeds), 'Semillas repetidas')
        seen.update(seeds)
        if name in selected:
            generate(name, jobs)

"""Las escenas se definen antes de evaluar el motor. Un vídeo por semilla."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
from Research.Factores15.escenas import generate,plan,require
from Research.Color16.series import verify
from Research.Color16.refuerzo import extra

SEEDS={'piloto':4201000003,'prueba':4211000003,'replica':4221000003,
       'largas':4231000003,'cierre':4241000003}
def design(name):
    return [(name,i,a) for _,i,a in plan('largas' if name=='largas' else 'prueba',SEEDS[name])]

def independent():
    seen=verify() | {a.seed for _,_,a in extra()}
    for name in SEEDS:
        tasks=design(name)
        group={a.seed for _,_,a in tasks}
        require(len(group)==len(tasks) and seen.isdisjoint(group),'Solapamiento')
        seen.update(group)

if __name__=='__main__':
    independent()
    for name in sys.argv[1:]:
        generate(name,design(name))

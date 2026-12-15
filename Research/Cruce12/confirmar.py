"""Nuevas semillas para la comprobación de entrega. No se reutilizan los vídeos previos."""
from pathlib import Path
import random
import sys

sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
from Research.Cruce12.crear import design,plan as first_plan,require,generate

STRATA={'general':120,'lateral':80,'corte':20,'control':50,'luz':50}


def plan():
    # Mantener los estratos, cambiar semillas de imagen, reloj y parámetros de captura.
    rng=random.Random(41796191)
    pool=design('contraste')
    out=[]
    for group,n in STRATA.items():
        for bare in (False,True):
            for slow in ([False,True] if group=='general' else [None]):
                items=[r for r in pool if r[2]==group and (r[6]=='sin_guante')==bare and
                       (slow is None or (r[10]>=5)==slow)]
                for row in rng.sample(items,n//(4 if group=='general' else 2)):
                    # Parámetros continuos propios de esta serie.
                    x=list(row)
                    x[3]=1328109761+7919*len(out)
                    if group in ('general','lateral','corte'):
                        x[10]=rng.uniform(5.1,8.6 if group=='lateral' else 9) if x[10]>=5 else rng.uniform(.65,4.95)
                        x[11]=(3.6*x[10] if group=='lateral' else
                               x[10]*rng.uniform(.45,.95) if group=='corte' else rng.uniform(18,24))
                    else:
                        x[11]=rng.uniform(5,16)
                    x[12]=rng.uniform(1.2,2)
                    out.append(x)
    prior={t[3] for t in first_plan()} | {t[3] for g in ['prueba','replica'] for t in design(g)}
    require(len(out)==len({r[3] for r in out})==320 and all(r[3] not in prior for r in out),'Semillas')
    rng.shuffle(out)
    return [('original',i,*v[2:]) for i,v in enumerate(out)]


if __name__=='__main__':
    generate(plan())

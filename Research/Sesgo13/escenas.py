"""Serie pareada de T90. Semillas separadas del desarrollo y distintas en la réplica."""
from pathlib import Path
import random
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from Research.Cruce12 import crear, confirmar

STRATA = {'general': 240, 'lateral': 160, 'corte': 40, 'control': 100, 'luz': 100}
BASE = {'prueba': 1424173919, 'replica': 1543290173, 'cierre': 1613581091}


def strata(name):
    if name == 'cierre':
        return {'general': 120, 'lateral': 80, 'corte': 20, 'control': 50, 'luz': 50}
    return STRATA


def plan(name):
    seed = BASE[name]
    rng = random.Random(seed)
    pool = crear.design('contraste')
    rows = []
    # Se reutilizan tipos de escenas, nunca vídeos ni resultados de la app.
    for group, count in strata(name).items():
        for bare in (False, True):
            for slow in ([False, True] if group == 'general' else [None]):
                choices = [x for x in pool if x[2] == group and (x[6] == 'sin_guante') == bare
                           and (slow is None or (x[10] >= 5) == slow)]
                for item in rng.sample(choices, count // (4 if group == 'general' else 2)):
                    row = list(item)
                    row[3] = seed + 7933 * len(rows)
                    if group in ('general', 'lateral', 'corte'):
                        row[10] = (rng.uniform(5.1, 8.6 if group == 'lateral' else 9)
                                   if row[10] >= 5 else rng.uniform(.65, 4.95))
                        if group == 'lateral':
                            row[11] = rng.uniform(3.2, 3.9) * row[10]
                        elif group == 'corte':
                            row[11] = row[10] * rng.uniform(.45, .95)
                        else:
                            row[11] = rng.uniform(16, 25)
                    else:
                        row[11] = rng.uniform(5, 16)
                    row[12:16] = [rng.uniform(1.2, 2), rng.random() < .12,
                                  rng.random() < .3, rng.random() < .15]
                    rows.append(row)
    previous = {r[3] for group in ('prueba', 'replica', 'contraste')
                for r in crear.design(group)} | {r[3] for r in confirmar.plan()}
    numbers = {r[3] for r in rows}
    crear.require(len(rows) == len(numbers) == sum(strata(name).values()) and
                  not previous.intersection(numbers), 'Semillas')
    rng.shuffle(rows)
    return [('original', i, *r[2:]) for i, r in enumerate(rows)]


if __name__ == '__main__':
    crear.generate(plan(sys.argv[1]))

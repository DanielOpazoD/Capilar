"""Bancos separados para un segundo decodificador y su verificación cerrada."""
import sys
import json
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor
import banco25


def source(split):
    if split=='serie':
        seed,n = 25005,192
    elif split=='confirmar':
        seed,n = 25006,72
    else:
        raise ValueError(split)
    banco25.SETS[split] = (seed,n)
    for row in banco25.design(split):
        i = row['group']
        if split=='serie' and row['variant'] not in (
              'lento','limpio',('rapido','mitad','coincide')[i%3],('doble','mixto')[i%2]):
            continue
        row['alternate'] = (i//4)%2==1
        yield row


if __name__=='__main__':
    w,split = Path(sys.argv[1]),sys.argv[2]
    clips = w/split/'clips'
    clips.mkdir(parents=True,exist_ok=False)
    groups = {}
    for row in source(split):
        groups.setdefault((row['group'],row['moving']),[]).append(row)
    with ProcessPoolExecutor(7) as pool,(clips.parent/'truth.jsonl').open('x') as out:
        for batch in pool.map(banco25.render_group,((clips,rows) for rows in groups.values())):
            for row in batch:
                print(json.dumps(row),file=out,flush=True)

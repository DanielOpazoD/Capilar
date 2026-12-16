"""Segunda evaluación. Nuevas semillas y duraciones continuas, sin reusar clips."""
import sys
from pathlib import Path
import json
from concurrent.futures import ProcessPoolExecutor
import numpy as np
import banco24


def design():
    saved = banco24.SEEDS['prueba']
    try:
        banco24.SEEDS['prueba'] = (249659,72)
        rng = np.random.default_rng(248902)
        references = np.linspace(.8,7.6,72)+rng.uniform(-.04,.04,72)
        rng.shuffle(references)
        for row in banco24.design('prueba'):
            ref = float(references[row['group']])
            if row['light']['duration']==row['cfg']['t90']:
                row['light']['duration'] = ref
            row['cfg']['t90'] = ref
            yield row
    finally:
        banco24.SEEDS['prueba'] = saved


if __name__=='__main__':
    folder = Path(sys.argv[1])/'confirmacion'
    clips = folder/'clips'
    clips.mkdir(parents=True,exist_ok=False)
    with ProcessPoolExecutor(8) as pool,(folder/'truth.jsonl').open('x') as f:
        for row in pool.map(banco24.generate,((clips,r) for r in design())):
            print(json.dumps(row),file=f,flush=True)

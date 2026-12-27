"""Los dos ensayos de 40 y 40B se consideran desarrollo para este contraste."""
from collections import defaultdict
import json
import numpy as np
from banco40 import ROOT,frames,TEST
from replica40 import scenes,GROUPS
from politica40 import policy
from politicaC40 import candidate
from contraste40 import proposals
from observar39 import save


if __name__=='__main__':
    scores = defaultdict(list)
    hands = {}
    for bank in (*TEST,*GROUPS):
        base = ROOT/bank
        hands[bank] = 0
        for r in (frames(bank) if bank in TEST else scenes(bank)):
            with np.load(base/'vistas'/(r['key']+'.npz')) as z:
                hist = json.loads(str(z['history']))
            x = json.loads((base/'modelo'/(r['key']+'.json')).read_text())
            by = {a['m']['tick']:a for a in x}
            event = candidate((row,label,by[row['meta']['tick']]) for row,label in proposals(hist))
            if event:
                assert r['T'] and event['at']>=r['start']+r['T']-1.e-7
                scores[r['seed']].append(abs(event['t90']-r['T'])/event['spread'])
                hands[bank] += 1
    factor = float(np.quantile([max(v) for v in scores.values()],.90,method='higher'))
    setup = dict(factor=factor,hashes=policy()['hashes'],hands=len(scores),events=hands)
    path = ROOT/'politicaC.json'
    if path.exists() and json.loads(path.read_text())!=setup:
        raise ValueError('No volver a calibrar un contraste ya cerrado')
    save(path,setup)
    print(hands,factor)

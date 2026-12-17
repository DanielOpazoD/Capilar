"""Efecto pareado del reflejo a igual mano, velocidad y movimiento de cámara."""
from collections import Counter,defaultdict
from itertools import product
import json
import numpy as np
from examenB48 import read,HERE,check

def analyze(rows,k):
    hands = defaultdict(dict)
    for r in rows:
        if r['source']!='replica-factor':
            continue
        hands[r['seed']][r['group'],r['spec']] = r['predictions'][k]
    assert len(hands)==96 and all(len(h)==4 for h in hands.values())
    counts = {}
    for a,b in product(('control','normal'),(False,True)):
        v = [h[a,b] for h in hands.values()]
        q = [p['error'] for p in v if p['ok']]
        counts[a+('_brillo' if b else '_base')] = dict(n=len(v),ok=len(q),hit=sum(p['hit'] for p in v),
            fp=sum(p['fp'] for p in v),mae=float(np.mean(q)) if q else None)
    both = []
    status = Counter()
    for h in hands.values():
        a,b = [h['normal',on] for on in (False,True)]
        status[str(int(a['ok']))+str(int(b['ok']))]+=1
        if a['ok'] and b['ok']:
            both.append(abs(a['value']['t90']-b['value']['t90']))
    return dict(cells=counts,matched=dict(status),paired=len(both),
        stable=sum(v<.25 for v in both),median=float(np.median(both)) if both else None)

if __name__=='__main__':
    check()
    x = read('replica')
    data = {k:analyze(x,k) for k in ('47','48','48B')}
    (HERE/'datos'/'Iluminacion48B.json').write_text(json.dumps(data,allow_nan=False,indent=2)+'\n')
    print(data['48B'])

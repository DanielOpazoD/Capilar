"""Demostración local. Se incrustan exclusivamente escenas de la comprobación lateral."""
import json
from base64 import b64encode
from hashlib import sha256
import numpy as np
from banco59 import HERE,ROOT,OUT
from lateral59 import FOLDER

HANDS = [1608002,1608024,1608018,1608025]

def items():
    meta = {r['key']:r for seed in HANDS for r in json.loads((FOLDER/f'{seed}.json').read_text())}
    out = []
    for r in json.loads((ROOT/'mapas.json').read_text()):
        if r['seed'] not in HANDS:
            continue
        key = r['key']
        a = (FOLDER/'clips'/(key+'.mp4')).read_bytes()
        assert sha256(a).hexdigest()==meta[key]['sha256']
        y,d = np.array(r['y']),np.array(r['d'])
        truth = d@y/np.dot(y,y) if r['T'] else np.zeros(len(d))
        body = {k:np.round(r[k],5).tolist() for k in ('pts','motion','d','maps','y','origin','rem','t')}
        out.append(dict(**body,ref=truth.round(5).tolist(),hand=r['seed'],slot=r['slot'],start=r['start'],
              fps=r['fps'],target=r['T'],source=b64encode(a).decode()))
    assert len(out)==8*len(HANDS)
    return out

if __name__=='__main__':
    template = (HERE/'Plantilla59.html').read_text()
    (OUT/'Explorar.html').write_text(template.replace('/*DATOS*/[]',json.dumps(items(),separators=(',',':'))))

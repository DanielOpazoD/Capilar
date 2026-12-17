"""Comparar dos MP4 con todos los píxeles idénticos hasta la decisión."""
from base64 import b64encode
import numpy as np
import json
from banco51 import HERE,BANK,OUT
from camara49 import profile
from resumen51 import read

def main():
    items = {r['key']:r for r in read('examen')}
    pairs = json.loads((HERE/'datos'/'errores.json').read_text())['twins']
    for pair in pairs:
        pair['clips'] = []
        for key in pair['keys']:
            r = items[key]
            movie = (BANK['examen'][0]/'clips'/(key+'.mp4')).read_bytes()
            x = np.arange(10*r['fps']+1)/r['fps']
            pair['clips'].append(dict(start=r['start'],truth=(100.-100.*profile(x,r)).round(5).tolist(),
                             src='data:video/mp4;base64,'+b64encode(movie).decode()))
    target = (HERE/'Pares.html').read_text().replace('/*PARES*/',json.dumps(pairs,separators=(',',':')))
    (OUT/'Pares.html').write_text(target)

if __name__=='__main__':
    main()

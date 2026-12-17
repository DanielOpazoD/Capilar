"""Navegar la malla realmente leída en cada cuadro y comparar las sondas del estudio."""
import json
from base64 import b64encode
from hashlib import sha256
import numpy as np
from banco45 import load_track
from malla50 import lattice,frame
from examen50 import sealed
from banco50 import EXAM,HERE,OUT,ROOT

CASES = [
    (1510006,'camara','Tres dedos y guante'),
    (1510018,'base','Malla sobre 108 píxeles'),
    (1510062,'camara','Acierto a los 5,74 s'),
    (1510067,'brillo','Reflejo sobre el contacto'),
    (1510131,'base','Acierto a los 6,42 s'),
    (1510135,'ambos','Seis relojes sesgados'),
    (1510142,'camara','Error de 2,46 s'),
    (1510141,'parcial','Falso positivo al 89 %')
]

def clip(r,title):
    path = EXAM[0]/'clips'/(r['key']+'.mp4')
    movie = path.read_bytes()
    assert sha256(movie).hexdigest()==r['sha256']
    z = load_track(EXAM[0]/(r['key']+'.npz'))
    with np.load(ROOT/'denso-examen'/(r['key']+'.npz')) as obs:
        time = obs['time']+z['m']['onset']
    b = frame(z)
    good = (z['at']<=b['at']+1.e-7)&(z['support']>=.4)&(z['spread']<1.25)
    shift = np.stack([np.interp(time,z['at'][good],col) for col in z['delta'][good].T],1)
    positions = np.c_[time-r['start'],shift]
    p = r['predictions']['50']
    return dict(title=title,id=r['seed'],fps=r['fps'],start=r['start'],width=r['width'],glove=r['glove'],
                points=lattice(z['m']).tolist(),offset=positions.tolist(),t=r['T'],
                time=p['value']['t90'],fp=p['fp'],error=p['error'],via=p['value']['branch'],
                src='data:video/mp4;base64,'+b64encode(movie).decode())

if __name__=='__main__':
    sealed()
    lookup = {(r['seed'],r['variant']):r for r in json.loads((ROOT/'resultados.json').read_text())}
    cases = [clip(lookup[s,k],title) for s,k,title in CASES]
    stats = json.loads((HERE/'datos/Resultados50.json').read_text())
    data = json.dumps(dict(cases=cases,stats=stats['probes']),separators=(',',':'),ensure_ascii=False,allow_nan=False)
    (OUT/'Explorar.html').write_text((HERE/'Mallas.html').read_text().replace('/*DATOS*/',data))

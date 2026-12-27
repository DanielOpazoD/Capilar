"""Ocho comparaciones de investigación sin red. Incrusta cada MP4 verificado."""
from base64 import b64encode
from hashlib import sha256
import json
import numpy as np
from base49 import ROOT,HERE,OUT
from examen49 import read,sealed
from banco45 import load_track
from huella47 import grid
from trazas49 import TIMES
from camara49 import profile

CASES = [
 (1504106,'camara','ambos','Reflejo en movimiento','Sin reflejo añadido','Con reflejo',1.2,
  'La misma recuperación se grabó dos veces con exposición automática. El brillo altera la curva naranja. En B, el error del reloj bajó de 0,59 s a 0,04 s. En A aumentó.'),
 (1504090,'camara','ambos','Mejor señal, aún sin cifra','Sin reflejo añadido','Con reflejo',3.7,
  'La corrección acerca las curvas, pero la segunda toma sigue sin aportar suficiente evidencia de recuperación. Acercar los colores no garantiza poder fechar el cruce.'),
 (1504020,'base','brillo','Medición recuperada','Luz de base','Con reflejo',1.7,
  'El lector anterior se abstuvo en B. La segunda oportunidad de 49 dio una cifra cercana al T90 simulado. La distancia entre las curvas aumentó ligeramente.'),
 (1504074,'base','brillo','Medición con error grande','Luz de base','Con reflejo',1.5,
  'El lector esperó hasta después del cruce para responder en B, pero fechó el evento casi tres segundos antes de donde ocurrió. Es una medición con error grande.'),
 (1504096,'reanuda','parcial','Pausa y reanudación','Se reanuda','Se detiene al 89 %',5.5,
  'Las curvas del tejido divergen después de la pausa. En A, el motor recuperó una medición con menos de medio segundo de error. En B se abstuvo.'),
 (1504055,'reanuda','parcial','Falso positivo heredado','Se reanuda','Se detiene al 89 %',6.3,
  'Los dos lectores dieron una cifra en B, aunque el tejido simulado nunca llegó al 90 %. En A se equivocaron por más de dos segundos.'),
 (1504055,'ambos','nulo','Brillo sin blanqueamiento','Recuperación','Solo reflejo',1.3,
  'El brillo barre ambas tomas. La segunda carece de blanqueamiento inicial. El simulador no define T90 para este control.'),
 (1504028,'reanuda','parcial','Dos archivos idénticos','Cruza a los 9,88 s','Se detiene al 89 %',9.9,
  'Los dos archivos originales son idénticos. Antes de comprimir, apenas diferían en 14 fotogramas por un nivel de color. El motor se abstuvo en ambas tomas.')
]

def clip(r):
    root = ROOT/r['source']
    data = (root/'clips'/(r['key']+'.mp4')).read_bytes()
    assert sha256(data).hexdigest()==r['sha256']
    z = load_track(root/(r['key']+'.npz'))
    points = []
    if z:
        ids = np.flatnonzero((z['support']>=.4)&(z['spread']<1.25))
        for i in ids:
            pts = grid(z['m'],z['delta'][i])[:25].round(2).tolist()
            points.append([round(float(z['at'][i]-r['start']),4),pts])
    m = r['diag']
    values = {}
    for k in ('48T','49'):
        item = r['predictions'][k]
        e = item['value']
        values[k] = dict(age=e['t90'],emission=e['at']-r['start'],fp=item['fp'],
                         hit=item['hit'],error=item['error']) if e else None
    curve = None if r['variant']=='nulo' else np.round(100.*(1.-profile(np.arange(501)/50.,r)),3).tolist()
    t = (TIMES+z['m']['onset']-r['start']).round(4).tolist() if 'raw' in m else None
    return dict(src='data:video/mp4;base64,'+b64encode(data).decode(),start=r['start'],points=points,
          T=r['T'],values=values,curve=curve,raw=m.get('raw'),corrected=m.get('clean'),
          t=t,reason=m['motivo'],sha=r['sha256'])

def build():
    sealed()
    lookup = {(r['seed'],r['variant']):r for r in read('sensor')}
    cases = []
    for i,(seed,a,b,title,left,right,sec,note) in enumerate(CASES):
        first,second = (lookup[seed,k] for k in (a,b))
        pair = [clip(first),clip(second)]
        comparable = i<4
        difference = []
        if comparable:
            for mode in ('raw','corrected'):
                difference.append(float(np.mean(abs(np.array(pair[0]['raw'])-pair[1][mode]))))
        assert (pair[0]['sha']==pair[1]['sha'])==(i==len(CASES)-1)
        cases.append(dict(seed=seed,n=first['n'],glove=first['glove'],fps=first['fps'],clips=pair,title=title,
                          seconds=sec,note=note,labels=[left,right],difference=difference))
    totals = json.loads((HERE/'datos/Resultados49.json').read_text())['total']['summary']
    pack = json.dumps(dict(cases=cases,totals=totals),ensure_ascii=False,allow_nan=False,separators=(',',':'))
    html = (HERE/'Visor.html').read_text()
    assert html.count('/*DATOS*/')==1
    (OUT/'Explorar.html').write_text(html.replace('/*DATOS*/',pack))

if __name__=='__main__':
    build()

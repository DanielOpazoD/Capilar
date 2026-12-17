"""Comparar tomas sincronizadas con los 25 parches reales del motor experimental."""
from pathlib import Path
from hashlib import sha256
import json,shutil
import numpy as np
from banco48 import OUT,ROOT,HERE
from banco45 import load_track
from huella47 import grid
from observar48 import field,evidence,checkpoint
from examen48 import read,sealed
from referencia48 import variants
from examenB48 import read as read_b

CASES = [
 (1484050,'directo','luz','Mismo relleno, distinta luz','Luz de base','Reflejo y sombra',
  'Solo cambiaron la luz, el reflejo y la sombra. Compara el tiempo emitido en ambas tomas.'),
 (1484019,'directo','inverso','Direcciones opuestas','Gradiente original','Gradiente invertido',
  'La recuperación media programada es idéntica. Se invirtió el orden de recuperación de los puntos del pulpejo.'),
 (1484025,'directo','inverso','Centro y periferia','Centro primero','Periferia primero',
  'El cambio del centro respecto del borde se invierte. La mano, el movimiento y la iluminación se conservan.'),
 (1484066,'reanuda','detenido','Pausa o detención al 89 %','Reanudación','Detención al 89 %',
  'Los píxeles son idénticos hasta la reanudación. En la segunda toma, el tiempo emitido es un falso positivo.'),
 (1484035,'luz','nulo','Tejido o solo reflejo','Con recuperación','Solo reflejo',
  'El reflejo recorre ambas tomas. Solo la primera tiene blanqueamiento del tejido seguido de recuperación.'),
 (1484014,'directo','luz','Tres dedos y guante','Luz de base','Con reflejo',
  'Una misma mano con tres dedos visibles. El modelo puede abstenerse cuando cambia la iluminación.'),
 (1487189,'despues','plana89','Error de 48 · Meseta plana','Recuperación completa','Detención plana',
  'Capilar 48 informó un tiempo en ambas tomas. Cambia a 48B para revisar la decisión al retirar el borde.'),
 (1487204,'antes','suave89','Error de 48 · Meseta gradual','Recuperación completa','Detención suave',
  'La segunda señal se aproxima al 89 % sin un frenado brusco. Compara el cierre falso de 48 con la abstención de 48B.'),
 (1490245,'antes','plana89','Error de 48B · Color previo','Recuperación completa','Detención plana',
  '48B aceptó ambas tomas. Al variar el color previo, 48C evita el falso positivo y pierde una recuperación real.'),
 (1487385,'antes','despues','Velocidad del tejido','Recuperación más rápida','Recuperación más lenta',
  'Solo se modificó la velocidad programada. El control más estricto de 48C pierde la cifra de la recuperación lenta.')]
def clip(r):
    stem = r['key']
    root = ROOT/r['source']
    path = root/'clips'/(stem+'.mp4')
    assert sha256(path.read_bytes()).hexdigest()==r['sha256']
    shutil.copyfile(path,OUT/'clips'/path.name)
    z = load_track(root/(stem+'.npz'))
    v = field(z,checkpoint(z))
    e = evidence(z,v)
    # Grupos completos, sin atribuir a una imagen inicial la información futura.
    start = r['start']
    times = [float(z['at'][ids[-1]]-start) for ids in v['rows']]
    ids = np.flatnonzero((z['support']>=.4)&(z['spread']<1.25))
    positions = [dict(at=round(float(z['at'][i]-start),4),
                  xy=grid(z['m'],z['delta'][i])[:25].round(2).tolist()) for i in ids]
    events,h = variants(r['predictions']['47']['value'],z)
    def outcome(e,fp):
        return dict(at=e['at']-start if e else None,value=e['t90'] if e else None,fp=bool(fp))
    from examenB45 import isolated
    versions = {k:outcome(u,isolated(u,r)['fp']) for k,u in events.items()}
    return dict(src='clips/'+path.name,start=start,t=times,points=positions,glove=r['glove'],n=r['n'],
         T=r['T'],versions=versions,central=h.get('apoyo_central'),score=h.get('indice'),
         tone=v['x'].round(2).tolist(),light=v['light'].round(2).tolist(),
         support=e['visible'].tolist(),cause=h['motivo'],fps=r['fps'])

if __name__=='__main__':
    sealed()
    (OUT/'clips').mkdir(exist_ok=True,parents=True)
    lookup = {(r['seed'],r['variant']):r for k in ('espacio','contraste') for r in read(k)}
    lookup.update({(r['seed'],r['variant']):r for r in read_b('limite')})
    cases = [dict(seed=n,title=title,legend=[a,b],note=note,clips=[clip(lookup[n,k]) for k in (x,y)])
             for n,x,y,title,a,b,note in CASES]
    src = (HERE/'Visor.html').read_text()
    assert src.count('/*DATOS*/')==1
    (OUT/'Explorar.html').write_text(src.replace('/*DATOS*/',json.dumps(cases,allow_nan=False,ensure_ascii=False)))

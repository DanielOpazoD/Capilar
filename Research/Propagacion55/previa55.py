"""Entrada a 55. Comprobar la firma del lector previo y recuperar su primer evento físico."""
from concurrent.futures import ProcessPoolExecutor
from unittest.mock import patch
import json,sys,os,time
import preparar54
from banco55 import read,EXAMS,BANK,ROOT,save,pool_init,files
from examen54 import score
from orden54 import tag,conflict,earliest,decide
from registro55 import sample
from banco45 import load_track
from observar48 import checkpoint
from datos55 import stored

def obtain(k):
    if k=='desarrollo':
        return [r for name in ('piloto','examen','transferencia','limite','desafio','principal','variable')
                  for _,r in stored(name)]
    d = json.loads((ROOT/f'lector-{k}.json').read_text())
    assert d['origin']==tag()
    return d['rows']

def video(k,pool,h):
    folder,ids = BANK[k]
    while not all((ROOT/'previa'/f'{i}.json').exists() for i in ids):
        time.sleep(3.)
    with patch.object(preparar54,'ROOT',ROOT),patch.dict(preparar54.BANK,{k:BANK[k]}):
        items = score(k,read(k),pool)
    for r in items:
        m = r['reader']
        if conflict(m):
            m = earliest(files(folder,r)[0],m)
            r['reader'] = m
        r.pop('predictions')
        r.pop('diag')
        r.pop('before')
    save(ROOT/f'lector-{k}.json',dict(origin=h,rows=items))
    print('preparado',k,len(items),flush=True)

def main(names):
    h = tag()
    pool_init()
    # Los procesos nuevos importan preparar54 sin los cambios del proceso padre.
    # Se sustituye la ruta de la caché en cada trabajador.
    with ProcessPoolExecutor(int(os.getenv('NCPU','3')),initializer=setup) as pool:
        for k in names:
            if not (ROOT/f'lector-{k}.json').exists():
                video(k,pool,h)
    assert h==tag()

def setup():
    pool_init()
    # signal de 54 conserva el valor por omisión fijado al importar.
    preparar54.signal.__defaults__ = (ROOT,)

if __name__=='__main__':
    main(sys.argv[1:] or list(BANK))

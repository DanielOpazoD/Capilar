"""Extraer los ejemplos de la réplica con verificación contra los originales."""
import shutil
from hashlib import sha256
from examen58b import results,sealed
from banco58b import BANK,HERE,OUT,files,save,EXAMS

def example():
    h = sealed()
    rows = [r for k in EXAMS for r in results(k,h) if r['diag']['route']=='adicional 58B']
    assert len(rows)==1
    r = rows[0]
    p = r['predictions']['58B']
    e = p['value']
    src = files(BANK[r['bank']][0],r)[0]
    assert sha256(src.read_bytes()).hexdigest()==r['sha256']
    shutil.copy2(src,OUT/'Adicional-58B.mp4')
    info = dict(mano=r['seed'],video=r['key'],sha256=r['sha256'],T=r['T'],t90=e['t90'],
            emision=e['at']-e['onset'],error=p['error'],guante=r['glove'],dedos=r['n'],
            residuo=r['x']['pre'][2],gradiente=r['x']['pre'][3])
    save(HERE/'datos/Adicional.json',info)
    print(info)

if __name__=='__main__':
    example()

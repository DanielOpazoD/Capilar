"""Ejemplo reproducible del cambio de reloj y ejemplo de abstención."""
import shutil
from banco58 import HERE,OUT,BANK,files,save
from examen58 import results,sealed

def main():
    h = sealed()
    rows = results('final',h)
    accepted = []
    for r in rows:
        p,q = (r['predictions'][k] for k in ('57','reloj'))
        if q['hit'] and p['error']>q['error'] and q['value'].get('via58'):
            accepted.append((p['error']-q['error'],r))
    r = max(accepted,key=lambda v:v[0])[1]
    e = r['predictions']['reloj']['value']
    shutil.copy2(files(BANK['final'][0],r)[0],OUT/'Ejemplo-simulado.mp4')
    info = dict(mano=r['seed'],video=r['key'],sha256=r['sha256'],T=r['T'],t90=e['t90'],
               previo=e['base58'],emision=e['at']-e['onset'])
    save(HERE/'datos/Ejemplo.json',info)
    print(info)

if __name__=='__main__':
    main()

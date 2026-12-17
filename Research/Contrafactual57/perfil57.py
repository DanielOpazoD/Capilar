"""Clasificación auxiliar de textura y color. No interviene en la admisión de un T90."""
from pathlib import Path
import subprocess,sys
from banco47 import decode,read,initial_frame
from banco57 import pool_init
from malla57 import obtain
from gradiente57 import grids,signals,vector
from patrones57 import seal,infer
from leer57 import choose

def score(data):
    u,a,b = data
    x = signals(u[None],a[None],b[None])[0]
    features = dict(media=vector(x))
    for name,indices in grids(x).items():
        features[name] = vector(x,indices)
    return infer(features)['tejido']

def report(path):
    seal()
    duration = float(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration',
        '-of','csv=p=0',str(path)],text=True).strip())
    if not 0.<duration<=40.0001:
        raise ValueError('Se necesita un video de hasta 40 segundos')
    t,im,raw = decode(path)
    z = read(t,im,raw,initial_frame(path)) if len(t) and t[-1]>=7. else None
    data = obtain((path,z)) if z is not None else None
    if data is None:
        return 'Sin mapa suficiente para comparar los patrones.'
    text = ['Apoyo a un cambio del tejido frente a un destello aislado. Escala experimental de 0 a 1.']
    for name,(s,threshold) in score(data).items():
        label = 'supera el corte' if s[0]>threshold else 'sin confirmar'
        text.append(f'{name} · {s[0]:.4f} · corte {threshold:.4f} · {label}'.replace('.',','))
    return '\n'.join(text)+'\nUn cambio parcial también puede superar el corte. Este análisis no confirma un T90.'

if __name__=='__main__':
    pool_init()
    if len(sys.argv)>2:
        raise SystemExit('Uso · Perfil-57.command [video]')
    target = sys.argv[1] if len(sys.argv)==2 else choose()
    if target:
        print('Capilar 57 · Prueba local de gradientes. Sin validación clínica.')
        try:
            print(report(Path(target).resolve()))
        except (ValueError,OSError,RuntimeError,subprocess.CalledProcessError) as exc:
            raise SystemExit('No se pudo analizar la grabación. '+str(exc))

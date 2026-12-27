"""Perfil retrospectivo para investigar el mapa, incluso cuando no se concede una cifra."""
import csv,subprocess,sys,tempfile
from pathlib import Path
import numpy as np
import cv2 as cv
from banco59 import pool_init
from leer59 import choose,tag
from candidato59 import prev
from medir59 import measure
from muestras58 import extract

def profile(path):
    tag()
    duration = float(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration',
             '-of','csv=p=0',str(path)],text=True).strip())
    if not 0.<duration<=40.0001:
        raise ValueError('Usa un archivo de hasta 40 s.')
    t,im,raw = prev.decode(path)
    z = prev.read(t,im,raw,prev.initial_frame(path)) if len(t) and t[-1]>=7. else None
    f = extract(z,None)
    if not f:
        raise ValueError('No hay registro suficiente del pulpejo hasta el control de 9,8 s.')
    w = measure(*(p[None] for p in f),show=True)[0]
    points = prev.grid(z['m'],np.zeros(2))[:25]
    trust = w['post'][3]<.1 and w['post'][6]>.20
    with tempfile.NamedTemporaryFile('w',dir=path.parent,prefix='Huella-59-',suffix='.csv',
                    newline='',encoding='utf-8-sig',delete=False) as stream:
        writer = csv.writer(stream)
        writer.writerow(['visita_s','retirada_estimada_s','desde_retirada_s','fila','columna',
                   'x_base_90','y_base_160','x_seguida_90','y_seguida_160','huella_inicial',
                   'remanente_local','proyeccion_fraccional','apoyo_nulo','solo_investigacion'])
        for j,(track,spatial) in enumerate(zip(w['trail'],w['maps'],strict=True)):
            # La coordenada se refiere al desplazamiento mediano de los tres cuadros muestreados.
            dx,dy = f[1][j,2:4]*max(1.,z['m']['radius'])
            for i,(x,y) in enumerate(points):
                writer.writerow([w['at'],w['onset'],track[0],i//5+1,i%5+1,x,y,x+dx,y+dy,
                                w['origin'][i],spatial[i],track[1] if trust else '',w['post'][3],1])
    return 'Perfil retrospectivo de 25 zonas y 46 instantes. No confirma un T90.'+(
        '' if trust else '\nSe omitió la fracción por posible ausencia de huella.')+'\n'+stream.name

if __name__=='__main__':
    pool_init()
    if len(sys.argv)>2:
        sys.exit('Uso · Perfil-59.command [video]')
    path = sys.argv[1] if len(sys.argv)==2 else choose()
    if not path:
        sys.exit(0)
    try:
        print(profile(Path(path).resolve()))
    except (OSError,RuntimeError,ValueError,IndexError,KeyError,AssertionError,subprocess.CalledProcessError,cv.error) as exc:
        sys.exit('Sin perfil. '+str(exc))

"""Exportar coordenadas y color de las 25 zonas en la visita del lector."""
import csv,subprocess,sys,tempfile
from pathlib import Path
import numpy as np
import cv2 as cv
from banco60 import pool_init
from leer60 import choose,tag,SELECTED
from candidato60 import prev,run
from medir59 import measure
from muestras58 import extract
from zonas60 import register
from contraste60 import curves

def sample(t,raw,z,event):
    if not len(t) or t[-1]<7.:
        raise ValueError('Faltan imágenes para seguir las 25 zonas. Graba al menos 10 s tras soltar.')
    f = extract(z,event)
    if not f:
        raise ValueError('Sin una trayectoria continua en la visita solicitada.')
    w = measure(*(p[None] for p in f),show=True)[0]
    a = register(t,raw,z,w['at'],detail=True)
    seq,info,m = curves(**{k:a[k][None] for k in ('t','rgb','local','shift','q')},
                     origin=np.asarray(w['origin'])[None],active=True,detail=True)
    return w,a,seq[0],{k:v[0] for k,v in m.items()}

def profile(path):
    tag()
    duration = float(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration',
             '-of','csv=p=0',str(path)],text=True).strip())
    if not 0.<duration<=40.0001:
        raise ValueError('Usa un archivo de hasta 40 s.')
    t,im,raw = prev.decode(path)
    z = prev.read(t,im,raw,prev.initial_frame(path)) if len(t) and t[-1]>=7. else None
    event,_ = run(path,SELECTED)
    w,a,seq,m = sample(t,raw,z,event)
    with tempfile.NamedTemporaryFile('w',dir=path.parent,prefix='Zonas-60-',suffix='.csv',
                    newline='',encoding='utf-8-sig',delete=False) as stream:
        writer = csv.writer(stream)
        writer.writerow(['visita_s','retirada_s','ancla_s','segundo_relativo','cuadro_s','vecino1_s','vecino2_s',
               'fila','columna','x_comun','y_comun','x_zona','y_zona','apoyo_cuadro','apoyo_mediano',
               'peso_optico','alerta_rojo','contraste_local','contraste_conjunto','huella_estimada',
               'metodo','solo_investigacion'])
        for j,time in enumerate(a['t']):
            weights = m['weight'][j]
            for k in range(25):
                writer.writerow([w['at'],w['onset'],a['anchor'],time,*a['triplets'][j],k//5+1,k%5+1,
                       *a['prior'][j,k],*a['observed'][j,k],a['confidence'][j,k],a['q'][j,k],
                       weights[k]/weights.sum(),m['flash'][j,k],m['clean'][j,k],seq[j,2],w['origin'][k],
                       event.get('via60','59') if event else 'abstención',1])
    return 'Perfil de 25 zonas y 46 instantes. La trayectoria por sí sola no confirma un T90.\n'+stream.name

if __name__=='__main__':
    pool_init()
    if len(sys.argv)>2:
        sys.exit('Uso · Perfil-60.command [video]')
    path = sys.argv[1] if len(sys.argv)==2 else choose()
    if not path:
        sys.exit(0)
    try:
        print(profile(Path(path).resolve()))
    except (OSError,RuntimeError,ValueError,IndexError,KeyError,AssertionError,subprocess.CalledProcessError,cv.error) as exc:
        sys.exit('Sin perfil. '+str(exc))

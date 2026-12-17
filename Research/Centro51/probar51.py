"""Entrada opcional en Mac. No modifica la app y no guarda el video analizado."""
import subprocess,sys,tempfile
from pathlib import Path
import numpy as np
import torch
import cv2 as cv
from candidato51 import run,matches,decode
from probar49 import message

def choose():
    code = """try
      return POSIX path of (choose file with prompt "Capilar 51 · Elige una grabación autorizada para investigación" of type {"public.movie"})
    on error number -128
      return ""
    end try"""
    return subprocess.check_output(['osascript','-e',code],text=True).strip()

def checked(path):
    e = run(path)
    if not e:
        return 'Sin medición confirmada. No se puede inferir una duración superior a 10 s.'
    t = decode(path)[0]
    n = int(np.searchsorted(t,e['at']+1.e-7,side='right'))
    # Un contenedor con marcas de tiempo distintas al recortar no certifica el cierre.
    failure = 'Sin cifra. No se pudo verificar el resultado con el video cortado en la emisión.'
    if n==0 or e['at']-e['onset']>10.+1.e-7 or e['instant']>e['at']+1.e-7:
        return failure
    with tempfile.TemporaryDirectory() as tmp:
        q = Path(tmp)/'prueba.mp4'
        process = subprocess.run(['ffmpeg','-nostdin','-v','error','-i',str(path),
            '-map','0:v:0','-frames:v',str(n),'-c:v','copy',str(q)],capture_output=True)
        if process.returncode:
            return failure
        times = decode(q)[0]
        if len(times)!=n or not np.allclose(times,t[:n],atol=.0001,rtol=0.) or not matches(e,run(q)):
            return failure
    result = message(dict(t90_s=e['t90'],retirada_en_video_s=e['onset'],
             emision_desde_retirada_s=e['at']-e['onset']))
    if e.get('via51')=='ajuste':
        initial = f"{e['original51']:.2f}".replace('.',',')
        return result+'\nAjuste del tiempo de Capilar 50 ('+initial+' s) con el centro óptico del pulpejo.'
    if e.get('via51')=='adicional':
        return result+'\nLectura adicional con el centro óptico y dos relojes. Pueden equivocarse juntos.'
    return result+'\nLectura de Capilar 50 conservada sin corrección de sitio.'

def main():
    interactive = len(sys.argv)==1
    selected = choose() if interactive else sys.argv[1]
    if not selected:
        return 0
    torch.set_num_threads(1)
    path = Path(selected).resolve()
    print('Capilar 51 · Solo investigación, sin validación clínica.\nAnálisis local de la grabación…',flush=True)
    status = 0
    try:
        if not path.is_file():
            raise ValueError('Archivo no disponible.')
        result = checked(path)
    except (OSError,ValueError,RuntimeError,cv.error,IndexError) as exc:
        result = 'No se pudo completar la comprobación. '+str(exc)
        status = 1
    print(result)
    if interactive:
        code = '''on run details
          display dialog (item 1 of details) with title "Capilar 51 · Investigación" buttons {"Cerrar"} default button 1
        end run'''
        subprocess.run(['osascript','-e',code,'--',result+'\n\nPrototipo sin validación clínica.'],check=True)
    return status

if __name__=='__main__':
    sys.exit(main())

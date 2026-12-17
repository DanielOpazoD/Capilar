"""Selector local de una grabación para el prototipo de investigación."""
from pathlib import Path
import subprocess
import sys
import torch
from lector49 import analyze

def choose():
    code = '''try
      return POSIX path of (choose file with prompt "Capilar 49 · Elige un video autorizado para investigación" of type {"public.movie"})
    on error number -128
      return ""
    end try'''
    return subprocess.check_output(['osascript','-e',code],text=True).strip()

def message(a):
    def sec(x):
        return f'{x:.2f} s'.replace('.',',')
    if a['t90_s'] is None:
        return 'Sin medición confirmada. '+a.get('motivo',a['estado']).capitalize()+'.\nEsto no indica que el T90 supere los 10 s.'
    age = sec(a['t90_s'])
    start = sec(a['retirada_en_video_s'])
    issued = sec(a['emision_desde_retirada_s'])
    return f'T90 óptico estimado de {age}\nRetirada a los {start} del video.\nEmisión {issued} después de iniciar la retirada.'

def main():
    interactive = len(sys.argv)==1
    video = choose() if interactive else sys.argv[1]
    if not video:
        return 0
    torch.set_num_threads(1)
    print('Capilar 49 · Solo investigación. Sin validación clínica.\nLeyendo en este Mac…',flush=True)
    status = 0
    try:
        if not Path(video).is_file():
            raise ValueError('Archivo no disponible.')
        msg = message(analyze(Path(video),'49'))
    except (OSError,ValueError,RuntimeError,IndexError) as exc:
        msg = 'No se pudo completar el análisis. '+str(exc)
        status = 1
    print(msg)
    if interactive:
        code = '''on run details
          display dialog (item 1 of details) with title "Capilar 49 · Investigación" buttons {"Cerrar"} default button 1
        end run'''
        subprocess.run(['osascript','-e',code,'--',msg+'\n\nExperimental, sin validación clínica.'],check=True)
    return status

if __name__=='__main__':
    sys.exit(main())

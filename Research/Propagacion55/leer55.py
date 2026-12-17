"""Prueba local de investigación en macOS con comprobación del instante de la lectura."""
import sys,subprocess,tempfile
from pathlib import Path
import numpy as np
import torch
import cv2 as cv
from candidato55 import run as evaluate_video,SPACE,TIME
from verificar55 import equivalent,trace
from banco47 import decode
from probar49 import message
from examen55 import sealed
from integridad52 import changed

def choose():
    code = """try
      return POSIX path of (choose file with prompt "Capilar 55 · Elige un video autorizado para investigación" of type {"public.movie"})
    on error number -128
      return ""
    end try"""
    return subprocess.check_output(['osascript','-e',code],text=True).strip()

def checked(path,models=SPACE):
    def run(video):
        return evaluate_video(video,models=models)
    sealed()
    cmd = ['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',str(path)]
    duration = float(subprocess.check_output(cmd,text=True).strip())
    if not 0.<duration<=40.0001:
        raise ValueError('Se necesita un video de hasta 40 s.')
    e,d = run(path)
    if not e:
        detail = 'Primera lectura aplazada por '+d['wait']+'. ' if d['wait'] else ''
        return (detail+'Sin T90 confirmado. Motivo de la abstención — '+d['why']+
                '.\nEsto no indica que el relleno haya superado 10 s.')
    if d['wait'] and not changed(path,d['start'],e['at']):
        return 'Sin T90 confirmado. No hay fotogramas distintos tras la primera decisión. Comprueba la grabación.'
    t = decode(path)[0]
    failure = 'Sin cifra. El recorte físico no permitió verificar la decisión.'
    if e['at']-e['onset']>10.+1.e-7 or e['instant']>e['at']+1.e-7:
        return failure
    with tempfile.TemporaryDirectory() as tmp:
        for j,stamp in enumerate([s['at'] for s in d['trail'] if s['action']=='esperar']+[e['at']]):
            n = int(np.searchsorted(t,stamp+1.e-7,side='right'))
            q = Path(tmp)/f'prueba{j}.mp4'
            process = subprocess.run(['ffmpeg','-nostdin','-v','error','-i',str(path),
                  '-map','0:v:0','-frames:v',str(n),'-c:v','copy',str(q)],capture_output=True)
            if process.returncode or not n:
                return failure
            timestamps = decode(q)[0]
            if len(timestamps)!=n or not np.allclose(timestamps,t[:n],atol=.0001,rtol=0.):
                return failure
            v,why = run(q)
            if why['wait']!=d['wait']:
                return failure
            if stamp<e['at']:
                if v is not None or trace(why)!=trace(d)[:j+1]:
                    return failure
            elif trace(d)!=trace(why) or not equivalent(e,v) or d['route']!=why['route'] or d.get('mix')!=why.get('mix'):
                return failure
    text = message(dict(t90_s=e['t90'],retirada_en_video_s=e['onset'],emision_desde_retirada_s=e['at']-e['onset']))
    if d['route']=='51':
        return text+'\nSe conserva la cifra de Capilar 51. No se verificó una nueva trayectoria.'
    wait = ('\nSe aplazó la primera decisión por '+d['wait']+'.') if d['wait'] else ''
    def segundos(t):
        return f'{t:.2f}'.replace('.',',')
    trail = ''.join(f"\n{segundos(step['at']-e['onset'])} s · {step['action']} · {step['reason']}" for step in d['trail'])
    detail = ''
    if 'base55' in e:
        shift = e['t90']-e['base55']
        signed = f'{shift:+.2f}'.replace('.',',')
        detail = f"\nPropuesta interna de 54 · {segundos(e['base55'])} s. Corrección de 55 · {signed} s."
    return text+wait+trail+detail+'\nForma estimada — '+d['mode']+'.\nRelojes — '+d['mix']+'.'

def main():
    args = sys.argv[1:]
    temporal = args[:1]==['--temporal']
    if temporal:
        args = args[1:]
    if len(args)>1:
        print('Uso · Medir-55.command [--temporal] [archivo]')
        return 2
    interactive = not args
    selected = choose() if interactive else args[0]
    if not selected:
        return 0
    torch.set_num_threads(1)
    path = Path(selected).resolve()
    print('Capilar 55 · Solo investigación, sin validación clínica.\nAnalizando localmente…',flush=True)
    if temporal:
        print('Variante temporal exploratoria con seguimiento anatómico de 54.',flush=True)
    status = 0
    try:
        if not path.is_file():
            raise ValueError('Archivo no disponible.')
        result = checked(path,TIME if temporal else SPACE)
        result += '\nUn reflejo móvil puede alterar el tiempo medido.'
    except (OSError,ValueError,RuntimeError,cv.error,subprocess.CalledProcessError,
            AssertionError,IndexError,KeyError) as exc:
        result = 'No se pudo completar la comprobación. '+str(exc)
        status = 1
    print(result)
    if interactive:
        script = '''on run details
          display dialog (item 1 of details) with title "Capilar 55 · Investigación" buttons {"Cerrar"} default button 1
        end run'''
        subprocess.run(['osascript','-e',script,'--',result+'\n\nPrototipo sin validación clínica.'],check=True)
    return status

if __name__=='__main__':
    sys.exit(main())

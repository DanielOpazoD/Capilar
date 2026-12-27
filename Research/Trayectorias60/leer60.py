"""Prueba local de investigación en macOS con comprobación del instante de la lectura."""
import sys,subprocess,tempfile
from pathlib import Path
import numpy as np
import torch
import cv2 as cv
from candidato60 import ARMS,run
from elegido60 import tag,SELECTED
from verificar60 import equivalent,trace
from banco47 import decode
from probar49 import message
from integridad52 import changed

def choose():
    code = """try
      return POSIX path of (choose file with prompt "Capilar 60 · Elige un video autorizado para investigación" of type {"public.movie"})
    on error number -128
      return ""
    end try"""
    return subprocess.check_output(['osascript','-e',code],text=True).strip()

def abstention(d,duration):
    reasons = {
        'sin fecha':'No se pudo establecer un instante de evaluación con imágenes suficientes.',
        'registro':'No se pudo seguir de forma continua la misma zona del dedo.',
        'comprobación anterior':'La primera estimación tuvo muy poco respaldo para aceptarla.',
        'huella':'No se pudo localizar la zona comprimida del pulpejo.',
        'huella inestable':'La posición estimada de la zona comprimida varía demasiado.',
        'sin apoyo previo':'Las comprobaciones previas no respaldan una medición fiable.',
        'veto de reposo':'La comprobación del color de reposo impide confirmar la medición.',
        'borde':'La zona de seguimiento queda demasiado cerca del borde del cuadro.',
        'saturación':'Hay demasiadas muestras de color saturadas.',
        'cierre débil tras esperar':'La recuperación sigue sin confirmarse tras observar más cuadros.',
        'señal insuficiente':'El cambio de color es débil o la estimación es demasiado incierta.',
        'falta plazo o reposo':'Faltan cuadros de reposo o tiempo de observación tras soltar.',
        'estado incompatible con el cierre':'La evolución del color impide confirmar que el relleno haya terminado.',
        'desacuerdo entre familias':'Las estimaciones del tiempo discrepan demasiado.',
        'fase no confirmada':'No hay evidencia suficiente de que el color haya recuperado el 90 %.',
        'esperar o repetir':'Se necesita una observación más larga o una toma más estable.',
        'recuperación sin corroborar':'Las señales del pulpejo no coinciden sobre el final del relleno.',
        'sin imágenes nuevas suficientes':'Faltan imágenes distintas después de la primera revisión.'}
    reason = reasons.get(d['why'],'La evidencia disponible es insuficiente para confirmar el cruce.')
    if duration<7.:
        length = f'{duration:.1f}'.replace('.',',')
        reason = 'El video dura '+length+' s. Es demasiado corto para revisar las 25 trayectorias.'
    advice = 'Al repetir, deja 1–2 s de reposo inicial y al menos 10 s tras soltar. Deja el pulpejo a la vista y evita mover el dedo o la cámara.'
    wait = 'Se aplazó la primera lectura. ' if d['wait'] else ''
    return 'Sin T90 confirmado. '+wait+reason+'\n'+advice+'\nLa falta de cifra no indica que el relleno haya superado 10 s.'

def checked(path,audit=None):
    if audit is not None:
        audit.clear()
    if SELECTED not in ARMS:
        raise ValueError('No se ha completado la elección del lector.')
    import json
    from banco60 import HERE
    proof = json.loads((HERE/'datos/Replica.json').read_text())
    if proof['sello']!=tag() or proof['eleccion']!=SELECTED or proof['diferencias']['newfp']!=0:
        raise ValueError('El lector no coincide con el evaluado en la réplica.')
    cmd = ['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',str(path)]
    duration = float(subprocess.check_output(cmd,text=True).strip())
    if not 0.<duration<=40.0001:
        raise ValueError('Se necesita un video de hasta 40 s.')
    e,d = run(path,SELECTED)
    if not e:
        return abstention(d,duration)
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
            v,why = run(q,SELECTED)
            if why['wait']!=d['wait']:
                return failure
            if stamp<e['at']:
                if v is not None or trace(why)!=trace(d)[:j+1]:
                    return failure
            elif trace(d)!=trace(why) or not equivalent(e,v) or d['route']!=why['route'] or d.get('mix')!=why.get('mix'):
                return failure
    if audit is not None:
        audit.update(event=e)
    text = message(dict(t90_s=e['t90'],retirada_en_video_s=e['onset'],emision_desde_retirada_s=e['at']-e['onset']))
    if not e.get('via60') and d['route']=='51' and not e.get('via57') and not e.get('via58'):
        return text+'\nSe conserva la cifra de Capilar 51. No se verificó una nueva trayectoria.'
    wait = ('\nSe aplazó la primera decisión por '+d['wait']+'.') if d['wait'] else ''
    def segundos(t):
        return f'{t:.2f}'.replace('.',',')
    trail = ''.join(f"\n{segundos(step['at']-e['onset'])} s · {step['action']} · {step['reason']}" for step in d['trail'])
    if e.get('via60'):
        detail = ('\n'+e['via60'].capitalize()+'. Mayor peso relativo en '+e['experto60']+
                 '.\nEl peso de un reloj no es la probabilidad de que el tiempo sea correcto.')
    else:
        detail = '\nSe mantuvo la lectura de Capilar 59.'
    return text+wait+trail+detail

def main():
    args = sys.argv[1:]
    if len(args)>1:
        print('Uso · Medir-60.command [archivo]')
        return 2
    interactive = not args
    selected = choose() if interactive else args[0]
    if not selected:
        return 0
    torch.set_num_threads(1)
    path = Path(selected).resolve()
    print('Capilar 60 · Solo investigación, sin validación clínica.\nAnalizando localmente…',flush=True)
    status = 0
    try:
        if not path.is_file():
            raise ValueError('Archivo no disponible.')
        result = checked(path)
        result += '\nUn reflejo móvil puede alterar el tiempo medido.'
    except (OSError,ValueError,RuntimeError,cv.error,subprocess.CalledProcessError,
            AssertionError,IndexError,KeyError) as exc:
        result = 'No se pudo completar la comprobación. '+str(exc)
        status = 1
    print(result)
    if interactive:
        script = '''on run details
          display dialog (item 1 of details) with title "Capilar 60 · Investigación" buttons {"Cerrar"} default button 1
        end run'''
        subprocess.run(['osascript','-e',script,'--',result+'\n\nPrototipo sin validación clínica.'],check=True)
    return status

if __name__=='__main__':
    sys.exit(main())

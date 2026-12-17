"""Visor local optativo de la trayectoria. El HTML de salida contiene imágenes."""
from base64 import b64encode
from pathlib import Path
import json,subprocess,sys,tempfile
import numpy as np
import cv2 as cv
from banco60 import HERE,pool_init
from candidato60 import prev
from leer60 import checked,choose
from perfil60 import sample

WARNING = ('El visor guardará junto al video un HTML que contiene 50 cuadros reducidos. '
           'Elige solo un video autorizado. Conserva el informe en privado.')

def create(path):
    audit = {}
    result = checked(path,audit)
    event = audit.get('event')
    t,im,raw = prev.decode(path)
    z = prev.read(t,im,raw,prev.initial_frame(path)) if t[-1]>=7. else None
    w,a,seq,g = sample(t,raw,z,event)
    def picture(at):
        j = int(np.argmin(abs(t-at)))
        return b64encode(cv.imencode('.png',im[j])[1]).decode()
    case = dict(title='Grabación local',status='Lectura comprobada' if event else 'Sin T90 confirmado',
           truth=None,old=None,age=event['t90'] if event else None,error=None,
           issue=w['at']-w['onset'],via=(event or {}).get('via60'),info=None,
           images=[picture(k) for k in a['stamps']],onset=w['onset'])
    strip = []
    for offset in (-1.,0.,.42,1.):
        at = float(t[np.argmin(abs(t-w['onset']-offset))])
        strip.append(dict(t=at-w['onset'],image=picture(at)))
    for k,u in [('sec',a['stamps']-w['onset']),('xy',a['observed']),('oldxy',a['prior']),
        ('q',a['confidence']),('weight',g['weight']/g['weight'].sum(1,keepdims=True)),
        ('clean',g['clean']),('time',a['t']),('signal',seq[:,2])]:
        case[k] = np.round(u.astype(float),5).tolist()
    data = dict(local=True,samples=[case],strip=strip,result=result)
    body = json.dumps(data,allow_nan=False,separators=(',',':')).replace('<','\\u003c')
    html = (HERE/'Plantilla60.html').read_text().replace('/*DATOS*/{}',body)
    with tempfile.NamedTemporaryFile(mode='w',dir=path.parent,prefix='Revision-60-',suffix='.html',
                                      encoding='utf-8',delete=False) as fp:
        fp.write(html)
    return Path(fp.name)

def main():
    pool_init()
    if len(sys.argv)>2:
        sys.exit('Uso · Revisar-60.command [video]')
    print(WARNING,flush=True)
    interactive = len(sys.argv)==1
    if interactive:
        hint = 'display dialog "'+WARNING+'" with title "Capilar 60 · Informe privado" buttons {"Cancelar","Elegir video"} default button 2 cancel button 1'
        if subprocess.run(['osascript','-e',hint],capture_output=True).returncode:
            return
    src = choose() if interactive else sys.argv[1]
    if not src:
        return
    try:
        f = create(Path(src).resolve())
        print('Visor de investigación sin validación clínica.\n'+str(f))
        if interactive:
            subprocess.run(['open',str(f)],check=True)
    except (OSError,RuntimeError,ValueError,IndexError,KeyError,AssertionError,subprocess.CalledProcessError,cv.error) as exc:
        sys.exit('No se pudo crear la revisión. '+str(exc))

if __name__=='__main__':
    main()

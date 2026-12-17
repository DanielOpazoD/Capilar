"""Visor local. Solo la capa de auditoría conoce el sitio y tiempo verdaderos."""
from base64 import b64encode
from hashlib import sha256
import json,sys
import numpy as np
from banco51 import ROOT,BANK,HERE,OUT,transport
from resumen51 import read
from datos51 import cached
from seguir51 import projection

def example(r,label,text,name):
    d,e,h = cached(r)
    path = BANK[name][0]/'clips'/(r['key']+'.mp4')
    data = path.read_bytes()
    assert sha256(data).hexdigest()==r['sha256']
    w = r['width']
    center = (np.array(r['spot_xy'])+.5)*w/90.-.5
    stamps = d['stamps']-r['start']
    ref = np.array([(transport(r,t)@np.r_[center,1.]+.5)*90./w-.5 for t in stamps])
    mat = d['mat']
    points = projection(mat,np.stack([np.zeros(2),d['shift']])).reshape(len(mat),4)
    rad = np.linalg.norm(mat[:,2:4],axis=1)*d['r']*.38
    xy = np.c_[stamps,ref,points,rad].round(4)
    t = np.linspace(.6,d['at']-d['onset']-.16,31)+d['onset']-r['start']
    trace = np.c_[t,d['series'][:,:,1].T].round(4)
    p = r['predictions']['51']
    a = r['clocks'][0]
    val = p['value']
    return dict(name=label,note=text,id=r['seed'],title=r['variant'],glove=r['glove'],fingers=r['n'],
          shine=r['spec'],source='data:video/mp4;base64,'+b64encode(data).decode(),
          xy=xy.tolist(),trace=trace.tolist(),start=r['start'],truth=r['T'],fps=r['fps'],
          hidden=r['release'],previous=r['prior']['t90'] if r['prior'] else None,
          reading=val['t90'] if val else None,latency=val['at']-r['start'] if val else None,
          instant=val['instant']-r['start'] if val else None,why=r['why'],fp=p['fp'],hit=p['hit'],
          early=p['early'],error=p['error'],network=a['net'],raw=a['raw'],
          location=r['site']['optico']['relative'],old=r['site']['anatomia']['relative'])

def choose(rows,name):
    selected = []
    used = set()
    def add(title,note,fn,order):
        a = [r for r in rows if r.get('site') and r['seed'] not in used and fn(r,*[r['predictions'][k] for k in ('50','51')])]
        if not a:
            return
        r = min(a,key=order)
        used.add(r['seed'])
        selected.append(example(r,title,note,name))
    def good(r):
        s = r['site']
        return (abs(r['T']-4.5)+1.2*s['optico']['relative']-.5*s['anatomia']['relative']-.4*r['rotation']-.25*r['glove'])
    add('Presión lateral','Se fija el centro del cambio de color. El círculo recorre la misma zona estimada de piel mientras se mueve el dedo.',
        lambda r,a,b: b['hit'] and r['why']=='ajuste' and r['shift'] and r['site']['optico']['relative']<.20 and r['site']['anatomia']['relative']>.35,good)
    add('Medición recuperada','El lector anterior se abstuvo. Al final del tramo, la señal y las comprobaciones del nuevo lector permitieron medir.',
        lambda r,a,b: b['hit'] and r['why']=='adicional',good)
    add('Error corregido','La nueva estimación entra en el margen de medio segundo. El instante en que se comunica la cifra se conserva.',
        lambda r,a,b: a['ok'] and not a['hit'] and b['hit'],lambda r:-r['predictions']['50']['error'])
    add('Un acierto perdido','En este video el ajuste empeoró una lectura que ya estaba dentro del margen. Un centro más plausible no garantiza un tiempo más preciso.',
        lambda r,a,b: a['hit'] and not b['hit'],lambda r:-r['predictions']['51']['error'])
    add('Pausa y reanudación','La recuperación se interrumpió y volvió a avanzar. Se puede seguir bien el sitio y aun así fechar mal el final.',
        lambda r,a,b: r['variant']=='reanuda' and b['ok'] and not b['hit'],lambda r:r['site']['optico']['relative'])
    add('Reflejo móvil','El brillo cambia de lugar y puede desplazar el centro estimado. Compara la cruz óptica con el blanco del simulador.',
        lambda r,a,b: r['spec'] and r['T'] and r['site']['optico']['relative']>.35,lambda r:-r['site']['optico']['relative'])
    add('Detención al 89 %','El tejido simulado no alcanzó el 90 %. La presencia de una huella óptica por sí sola no autoriza un tiempo.',
        lambda r,a,b: r['variant']=='parcial' and not b['value'],lambda r:r['site']['optico']['relative'])
    add('Falso positivo','Esta respuesta no debió emitirse. Un falso puede ser un cruce inexistente o una respuesta anterior al cruce real.',
        lambda r,a,b: b['fp'],lambda r:(r['variant']!='parcial',r['site']['optico']['relative']))
    return selected

def main(name):
    scenes = choose(read(name),name)
    print('Escenas',[(s['name'],s['id']) for s in scenes])
    report = json.loads((HERE/'datos'/(name+'.json')).read_text())
    payload = dict(scenes=scenes,summary=report['summary'],clocks=report['clocks'],name=name)
    document = (HERE/'Explorar.html').read_text().replace('/*DATOS*/',json.dumps(payload,
              ensure_ascii=False,allow_nan=False,separators=(',',':')))
    (OUT/'Explorar.html').write_text(document)

if __name__=='__main__':
    main(sys.argv[1] if len(sys.argv)>1 else 'examen')

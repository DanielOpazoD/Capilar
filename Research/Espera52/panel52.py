"""Visor local de ejemplos elegidos para estudiar decisiones y errores, sin datos personales."""
from base64 import b64encode
from hashlib import sha256
import json
import numpy as np
from banco52 import BANK,ROOT,HERE,OUT
from seguir51 import projection
from preparar52 import read as inputs
from resumen52 import read,compare_pair
from candidato52 import decide

def view(r,title,note):
    _,d = inputs(r)
    a,b = compare_pair(r)
    path = BANK[r['bank']][0]/'clips'/(r['key']+'.mp4')
    raw = path.read_bytes()
    assert sha256(raw).hexdigest()==r['sha256']
    meta = r['reader']
    m = meta['m']
    states = []
    for j in range(1+int('second' in r['diag'])):
        e,diag = decide(dict(meta,calls=meta['calls'][:j+1]))
        p = meta['calls'][j]
        key = 'ab'[j]
        samples = d[key+'_dense']
        t = np.linspace(.6,p['span']-.14,len(samples))
        # Sin reescalar por el nivel final. Cada curva utiliza solo el corte seleccionado.
        trace = np.c_[t,samples[:,0]-np.mean(samples[:3,0]),samples[:,4]-np.mean(samples[:3,4])]
        matrix = d[key+'_mat']
        stamps = d[key+'_stamps']-m['onset']
        point = projection(matrix,d['shift'][None])[:,0,:]
        rad = d['radius']*.38*np.linalg.norm(matrix[:,2:4],axis=1)
        xy = np.c_[stamps,point,rad].round(4)
        states.append(dict(phase=diag['mode'],why=diag['why'],wait=diag['wait'],route=diag['route'],
                 mix=diag.get('mix'),t90=e['t90'] if e else None,at=p['span'],line=trace.round(4).tolist(),
                 xy=xy.tolist(),clocks=[p[k] for k in ('continuous','resume','age','net')]))
    assert states[-1]['t90']==(b['value']['t90'] if b['value'] else None)
    return dict(title=title,note=note,id=r['key'][:8],hand=r['seed'],kind=r['variant'],states=states,
        onset=m['onset'],start=r['start'],T=r['T'],prev=a['value']['t90'] if a['value'] else None,
        fps=r['fps'],glove=r['glove'],fingers=r['n'],reflection=r['spec'],hit=b['hit'],fp=b['fp'],
        error=b['error'],file='data:video/mp4;base64,'+b64encode(raw).decode())

def examples(rows):
    chosen = []
    used = set()
    def add(label,info,check,order):
        pool = [r for r in rows if r.get('site') and r['seed'] not in used and r['diag']['route']!='51' and
            check(r,*compare_pair(r))]
        if pool:
            r = min(pool,key=order)
            used.add(r['seed'])
            chosen.append(view(r,label,info))
    def improvement(r):
        a,b = compare_pair(r)
        return (b['error'] or 0.)-(a['error'] or 0.)+.5*r['site']['optico']['relative']
    add('Una pausa que sí terminó','El color volvió a cambiar. Compara el reloj continuo con el de reanudación y revisa cuánto tardó el sistema en responder.',
        lambda r,a,b:r['variant']=='reanuda' and 'second' in r['diag'] and b['hit'] and not a['hit'],
        lambda r:improvement(r)+int(r['diag']['mode']!='reanuda'))
    add('Una pausa sin cierre','El simulador mantuvo el color por debajo del 90 %. Aplazar permitió retirar la propuesta antes de emitirla.',
        lambda r,a,b:'second' in r['diag'] and not b['value'] and a['fp'] and not r['T'],lambda r:r['diag']['start']-r['start'])
    add('Recuperación continua','La primera lectura fue suficiente. El punto estimado y el momento en que se informa son dos instantes distintos.',
        lambda r,a,b:r['variant']=='normal' and b['hit'] and r['diag']['route']=='directa' and r['diag']['mode']=='continua',
        lambda r:abs(r['T']-3.)-.3*r['glove']-.2*r['rotation']-.15*r['spec'])
    add('Una cifra nueva','La versión anterior se abstuvo. En el segundo tramo de la ventana hubo concordancia suficiente para añadir una cifra.',
        lambda r,a,b:r['diag']['route']=='adicional' and b['hit'],lambda r:r['predictions']['52']['error'])
    add('Una espera costosa','La primera propuesta era suficientemente precisa. Esperar añadió tiempo y no garantizó una mejora.',
        lambda r,a,b:'second' in r['diag'] and a['hit'] and not b['hit'],
        lambda r:-(r['predictions']['52']['error'] or 0.))
    add('Un acierto perdido','La nueva combinación desplazó una estimación que ya estaba a menos de medio segundo del valor simulado.',
        lambda r,a,b:a['hit'] and b['ok'] and not b['hit'],lambda r:-(r['predictions']['52']['error'] or 0.))
    add('Un falso positivo','Esta es una falsa confirmación. El programa comunicó una cifra cuando aún no había un cruce comprobable en la simulación.',
        lambda r,a,b:b['fp'],lambda r:r['diag']['start']-r['start'])
    add('Una reanudación omitida','La recuperación se reanudó. El algoritmo no consiguió medirla dentro del margen solicitado.',
        lambda r,a,b:r['variant']=='reanuda' and b['ok'] and not b['hit'] and r['diag']['mode']=='continua',
        lambda r:-r['predictions']['52']['error'])
    add('Relleno de 8 a 10 segundos','Queda muy poco tiempo para observar una estabilización. Una abstención no demuestra que el T90 supere los diez segundos.',
        lambda r,a,b:r['variant']=='lento',lambda r:abs(r['T']-9.))
    return chosen

def main():
    items = examples([dict(r,bank=name) for name in ('examen','transferencia') for r in read(name)])
    print([(v['title'],v['id'],len(v['states']),v['states'][-1]['phase']) for v in items])
    assert len(items)>=5
    html = (HERE/'Explorar.html').read_text()
    (OUT/'Explorar.html').write_text(html.replace('/*DATOS*/',json.dumps(items,ensure_ascii=False,allow_nan=False,separators=(',',':'))))

if __name__=='__main__':
    main()

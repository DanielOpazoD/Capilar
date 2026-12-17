"""Explorar las visitas del lector con ejemplos simulados. La referencia solo se dibuja al final."""
from base64 import b64encode
from hashlib import sha256
import json,sys
from base64 import b64decode
import numpy as np
from banco54 import HERE,BANK,OUT,ROOT
from preparar51 import files,pool_init
from banco45 import load_track
from seguir51 import motion,projection
from candidato53 import mode
from candidato54 import decide
from resumen54 import read
from gradiente54 import map_at

def view(r,title,note):
    a,b = (r['predictions'][k] for k in ('53','54'))
    path,track = files(BANK[r['bank']][0],r)
    raw = path.read_bytes()
    assert sha256(raw).hexdigest()==r['sha256']
    meta = r['reader']
    m = meta['m']
    z = load_track(track)
    states = []
    with np.load(ROOT/'vistas'/(r['key']+'.npz')) as data:
        dense = data['dense']
    for step in r['diag']['trail']:
        j = step['index']
        p,u = meta['calls'][j],meta['trust'][j]
        e,d = decide(dict(meta,calls=meta['calls'][:j+1],trust=meta['trust'][:j+1]))
        s = meta['selection'][j]
        g = map_at(z,p['span'])
        use = ((z['at']<=p['at']+1.e-7)&(z['support']>=.4)&(z['spread']<1.25))
        radius0 = m['radius']
        theta = np.radians(m['pose'][2])
        base = np.array(m['origin'])+np.asarray(m['pose'][3:5])*radius0
        centers = np.c_[z['at'][use]-m['onset'],base+z['delta'][use]]
        patch = dict(pos=centers.round(4).tolist(),r=radius0,angle=float(theta))
        field = np.c_[g[0],g[3][:,:25],g[4][:,:25]].round(3).tolist() if g is not None else []
        samples = dense[j]
        t = np.linspace(.6,p['span']-.14,len(samples))
        line = np.c_[t,samples[:,0]-np.mean(samples[:3,0]),samples[:,4]-np.mean(samples[:3,4])]
        v = motion(path,z,p['at'])
        shift = np.array(meta['anchor'])-v['base']
        matrix = v['mat']
        point = projection(matrix,shift[None])[:,0,:]
        radius = v['r']*.38*np.linalg.norm(matrix[:,2:4],axis=1)
        xy = np.c_[v['age'],point,radius].round(4)
        w = u['witness']
        states.append(dict(field=field,patch=patch,phase=mode(p),why=step['reason'],action=step['action'],
            mix=d.get('mix'),t90=e['t90'] if e else None,at=p['span'],line=line.round(4).tolist(),
            xy=xy.tolist(),clocks=u['t']+[u['phase'][0]],weights=u['council']['weights'],
            mixTimes=s['times'][-2:],space=s['weight'],visible=s['visible'],support=s['support'],power=u['accept'],change=u['change'],worth=u['worth'],conf=u['confidence'],
            sectors=w['since']['votes'] if w and j else None,expert=u['council']['first']))
    assert states[-1]['t90']==(b['value']['t90'] if b['value'] else None)
    return dict(title=title,note=note,id=r['key'][:8],hand=r['seed'],kind=r['variant'],states=states,
        onset=m['onset'],start=r['start'],T=r['T'],prev=a['value']['t90'] if a['value'] else None,
        prevAt=a['value']['at']-m['onset'] if a['value'] else None,
        fps=r['fps'],glove=r['glove'],fingers=r['n'],reflection=r['spec'],hit=b['hit'],fp=b['fp'],
        error=b['error'],file='data:video/mp4;base64,'+b64encode(raw).decode())

def examples(rows):
    out = []
    seen = set()
    def take(title,note,criterion,rank=lambda r:0):
        choices = []
        for r in rows:
            if r['seed'] in seen or not r['diag']['trail'] or r.get('corrected'):
                continue
            a,b = (r['predictions'][k] for k in ('53','54'))
            if criterion(a,b,r['diag'],r):
                choices.append(r)
        if choices:
            winner = max(choices,key=rank)
            out.append(view(winner,title,note))
            seen.add(winner['seed'])
    take('La malla corrige el tiempo','La lectura anatómica desplaza la estimación. Prueba el reparto fijo y compáralo con el peso elegido por el modelo.',
         lambda a,b,d,r:a['ok'] and not a['hit'] and b['hit'] and not r.get('corrected') and r['reader']['selection'][d['index']]['weight']>.5 and r['width']>=144 and r['T']<7.9,
         lambda r:(r['glove'],r['predictions']['53']['error']-r['predictions']['54']['error']))
    take('Recuperación tras una pausa','La curva vuelve a cambiar tras la pausa. Compara la propuesta de la primera visita con la decisión final.',
         lambda a,b,d,r:r['group']=='retoma' and d['wait'] and b['hit'] and len(d['trail'])>1,
         lambda r:(r['diag']['route']=='intermedia',r['width'],r['glove'],r['predictions']['53']['error'] or 0.))
    take('Confirmación anticipada','La evidencia permitió responder en una revisión intermedia. La cifra queda fija aunque la grabación continúe.',
         lambda a,b,d,r:d['route']=='intermedia' and b['hit'],lambda r:(r['width'],len(r['diag']['trail'])))
    take('Una nueva medición','El apoyo del tejido, el control de reposo y el acuerdo temporal permitieron recuperar esta abstención.',
         lambda a,b,d,r:d['route']=='adicional 54' and not a['value'] and b['hit'])
    take('Se mantiene el consenso','El apoyo independiente de la malla quedó por debajo de 0,75. Se mantiene la estimación de 53.',
         lambda a,b,d,r:a['hit'] and b['hit'] and r['reader']['selection'][d['index']]['weight']==0.,
         lambda r:abs(np.diff(r['reader']['selection'][r['diag']['index']]['times'][-2:])[0]))
    take('Pausa sin cruce','La simulación se detuvo antes del 90 %. En este caso esperar evitó comunicar una cifra.',
         lambda a,b,d,r:d['wait'] and not r['T'] and not b['value'] and d['trail'][-1]['action']=='abstenerse',
         lambda r:bool(r['predictions']['53']['fp']))
    take('Un error que importa','La combinación de relojes empeoró una lectura que la versión anterior había acertado.',
         lambda a,b,d,r:a['hit'] and b['ok'] and not b['hit'] and not r.get('corrected'),lambda r:r['predictions']['54']['error'] or 0.)
    take('Falso positivo','El sistema dio una cifra aunque la simulación no alcanzó el 90 % en el plazo observado.',
         lambda a,b,d,r:b['fp'] and not r['T'],lambda r:not r['predictions']['53']['fp'])
    take('Relleno lento sin cifra','El simulador alcanzó el T90, pero el lector no encontró evidencia suficiente para confirmarlo.',
         lambda a,b,d,r:(r['T'] or 0.)>=8. and not b['value'] and d['trail'][-1]['action']=='abstenerse',
         lambda r:r['T'] or 0.)
    return out

def main():
    pool_init()
    if 'piloto' in sys.argv:
        a = [dict(r,bank='piloto') for r in json.loads((ROOT/'resultados-piloto.json').read_text())['rows']]
        codes = examples(a)
    elif 'previo' in sys.argv:
        from examen54 import sealed,results,EXAMS
        seal = sealed()
        codes = examples([dict(r,bank=k) for k in EXAMS for r in results(k,seal)])
    else:
        banks = read()
        codes = examples(sum(banks.values(),[]))
    text = (HERE/'Explorar.html').read_text().replace('/*DATOS*/',json.dumps(codes,ensure_ascii=False,allow_nan=False,separators=(',',':')))
    (OUT/'Explorar.html').write_text(text)
    (OUT/'Ejemplo-simulado.mp4').write_bytes(b64decode(codes[0]['file'].split(',')[1]))
    (OUT/'Ejemplo-simulado.json').write_text(json.dumps({k:v for k,v in codes[0].items() if k!='file'},ensure_ascii=False,indent=2,allow_nan=False)+'\n')
    print([(r['title'],r['id'],len(r['states'])) for r in codes])

if __name__=='__main__':
    main()

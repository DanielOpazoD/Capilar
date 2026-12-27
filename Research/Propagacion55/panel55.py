"""Explorar las visitas del lector con ejemplos simulados. La referencia solo se dibuja al final."""
from base64 import b64encode
from hashlib import sha256
import json,sys
from base64 import b64decode
import numpy as np
from banco55 import HERE,BANK,OUT,ROOT
from preparar51 import files,pool_init
from banco45 import load_track
from seguir51 import motion,projection
from candidato53 import mode
from candidato55 import decide
from resumen55 import read
from gradiente54 import map_at

def view(r,title,note):
    a,b = (r['predictions'][k] for k in ('54','55'))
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
        nets = meta['estimaciones'][j]
        wave = None
        if nets:
            wave = [nets[k]['time'] for k in ('espacio','onda')]
        states.append(dict(wave=wave,previous=s['time'],field=field,patch=patch,phase=mode(p),why=step['reason'],action=step['action'],
            mix=d.get('mix'),t90=e['t90'] if e else None,at=p['span'],line=line.round(4).tolist(),
            xy=xy.tolist(),clocks=u['t']+[u['phase'][0]],weights=u['council']['weights'],
            mixTimes=s['times'][-2:],space=s['weight'],visible=s['visible'],support=s['support'],power=u['accept'],change=u['change'],worth=u['worth'],conf=u['confidence'],
            sectors=w['since']['votes'] if w and j else None,expert=u['council']['first']))
    assert states[-1]['t90']==(b['value']['t90'] if b['value'] else None)
    return dict(lag=delays(r),title=title,note=note,id=r['key'][:8],hand=r['seed'],kind=r['variant'],states=states,
        onset=m['onset'],start=r['start'],T=r['T'],prev=a['value']['t90'] if a['value'] else None,
        prevAt=a['value']['at']-m['onset'] if a['value'] else None,
        fps=r['fps'],glove=r['glove'],fingers=r['n'],reflection=r['spec'],hit=b['hit'],fp=b['fp'],
        error=b['error'],file='data:video/mp4;base64,'+b64encode(raw).decode())

def delays(r):
    if r['bank']!='ondas':
        return None
    return json.loads((ROOT/'mapas-ondas.json').read_text())[r['key']]

def valid(r):
    d,m = r['diag'],r['reader']
    if not d['trail'] or r.get('reordered') or any(not m['estimaciones'][a['index']] for a in d['trail']):
        return False
    z = load_track(files(BANK[r['bank']][0],r)[1])
    return all(map_at(z,m['calls'][s['index']]['span']) is not None for s in d['trail'])

def examples(banks):
    out = []
    if 'ondas' in banks:
        # Elegir una pareja completa con la misma luz, el mismo plazo y el mismo tejido.
        pairs = []
        for r,s in zip(banks['ondas'][::6],banks['ondas'][1::6]):
            assert r['seed']==s['seed'] and r['variant']=='uniforme' and s['variant']=='onda'
            if s['delay54']!=1.5 or not valid(r) or not valid(s):
                continue
            if min(a['reader']['calls'][a['diag']['trail'][-1]['index']]['span'] for a in [r,s])<9.8-1.e-7:
                continue
            if not (delays(r) and delays(s)):
                continue
            pairs.append((r,s))
        if pairs:
            r,s = max(pairs,key=lambda p:(p[1]['predictions']['55']['hit'],p[1]['width'],
                          np.linalg.norm(delays(p[1])['plano'])-np.linalg.norm(delays(p[0])['plano'])))
            out.append(view(s,'Onda en el pulpejo','El simulador distribuyó el comienzo del cambio a lo largo de 1,50 s. Compara las zonas con las del ejemplo 02. El T90 programado es idéntico.'))
            out.append(view(r,'Cambio simultáneo','La misma mano y la misma curva media que en el ejemplo 01. Aquí las zonas se recuperan a la vez. La cámara puede crear desfases aparentes.'))
    seen = {v['hand'] for v in out}
    def take(title,note,criterion,rank=lambda r:0,source='examen'):
        a = [r for r in banks[source] if r['seed'] not in seen and
            criterion(r['predictions']['54'],r['predictions']['55'],r['diag'],r)]
        r = next((v for v in sorted(a,key=rank,reverse=True) if valid(v)),None)
        if r:
            out.append(view(r,title,note))
            seen.add(r['seed'])
    take('Una nueva medición','El primer lector se abstuvo. En el control final de 55 coincidieron los relojes, la evidencia de cierre y las comprobaciones de imagen.',
        lambda a,b,d,r:b['hit'] and not a['value'],lambda r:(r['T']>=6.,r['glove'],r['width']))
    take('Pausa y reanudación','El lector aplazó la decisión. Cambia entre cortes para revisar qué información estaba disponible en cada momento.',
        lambda a,b,d,r:b['ok'] and d['wait'] and len(d['trail'])>1 and r['group']=='retoma',
        lambda r:(r['predictions']['55']['hit'],len(r['diag']['trail'])))
    take('Reflejo en movimiento','El canal rojo también varía a medida que se desplaza la luz. La coincidencia entre zonas por sí sola es insuficiente.',
         lambda a,b,d,r:r['spec'] and b['ok'],lambda r:(r['glove'],r['width'],r['T']))
    take('Un acierto perdido','La estimación de 54 estaba a menos de medio segundo. La corrección de 55 aumentó el error.',
         lambda a,b,d,r:a['hit'] and b['ok'] and not b['hit'],lambda r:r['predictions']['55']['error'])
    take('Falso positivo','Los dos lectores dieron una cifra aunque el simulador nunca alcanzó el 90 % en el tiempo observado.',
         lambda a,b,d,r:b['fp'] and not r['T'])
    take('Recuperación lenta','Hubo un cruce real en la simulación, pero faltó evidencia para confirmar la cifra.',
         lambda a,b,d,r:(r['T'] or 0.)>=8. and not b['value'] and d['trail'] and d['trail'][-1]['action']=='abstenerse')
    return out

def counterexample():
    from direccion55 import PEOPLE,DIR
    from banco47 import decode
    choices = []
    for i in PEOPLE:
        a = json.loads((DIR/f'{i}.json').read_text())
        x,y = a[1],a[3]
        if not x['measure'] or not y['measure']:
            continue
        theta = x['angle']
        axis = np.array([np.cos(theta),np.sin(theta)])
        c,d = [np.array(r['measure']['vecinos']) for r in [x,y]]
        if c@axis>0. and d@axis<0.:
            choices.append((min(c@axis,-d@axis),x,y))
    _,x,y = sorted(choices,key=lambda item:item[0])[len(choices)//2]
    def video(r):
        path = DIR/'clips'/(r['key']+'.mp4')
        b = path.read_bytes()
        assert sha256(b).hexdigest()==r['sha256']
        q = r['measure']['vecinos']
        return dict(t0=float(decode(path)[0][-1])-10.,angle=float(np.arctan2(q[1],q[0])),
            file='data:video/mp4;base64,'+b64encode(b).decode())
    assert x['T']==y['T'] and x['angle']==y['angle']
    return dict(orientation=x['angle'],T=x['T'],hand=x['hand'],pair=[video(x),video(y)])

def main():
    pool_init()
    codes = examples(read() if 'piloto' not in sys.argv else read(['examen']))
    text = (HERE/'Explorar.html').read_text().replace('/*DATOS*/',json.dumps(codes,ensure_ascii=False,allow_nan=False,separators=(',',':')))
    text = text.replace('/*LUZ*/',json.dumps(counterexample(),allow_nan=False))
    (OUT/'Explorar.html').write_text(text)
    (OUT/'Ejemplo-simulado.mp4').write_bytes(b64decode(codes[0]['file'].split(',')[1]))
    (OUT/'Ejemplo-simulado.json').write_text(json.dumps({k:v for k,v in codes[0].items() if k!='file'},ensure_ascii=False,indent=2,allow_nan=False)+'\n')
    print([(r['title'],r['id'],len(r['states'])) for r in codes])

if __name__=='__main__':
    main()

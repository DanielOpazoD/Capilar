"""Contrastar información de la señal, estimación forzada y lectura selectiva."""
from collections import defaultdict,Counter
from pathlib import Path
import csv,json
import numpy as np
from examen50 import sealed
from preparar50 import dataset
from rasgos50 import SIDES,MODES
from banco50 import HERE,ROOT,OUT
from resumen49 import overview,compare

def report(d,rows,s):
    y = np.array([r['T'] or 0. for r in rows])
    e = np.abs(s['t']-y[:,None])
    seed = np.array([r['seed'] for r in rows])
    pos = y>0
    data = {}
    def subset(name,k):
        k = pos&k
        data[name] = dict(n=int(k.sum()),mae=e[k].mean(0).tolist(),hits=(e[k]<.5).sum(0).tolist())
    subset('todos',pos)
    for w in (108,144,216):
        subset(str(w),d['width']==w)
    for key in ('base','brillo','camara','ambos','reanuda'):
        subset(key,np.array([r['variant']==key for r in rows]))
    subset('reflejo',np.array([r['spec'] for r in rows]))
    subset('sin_reflejo',np.array([not r['spec'] for r in rows]))
    # Remuestrear con reemplazo por mano, conservando los mapas ausentes en su mano.
    by = np.zeros((144,16))
    np.add.at(by,seed[pos]-1510001,np.c_[e[pos],np.ones(pos.sum())])
    rng = np.random.default_rng(50012)
    sim = rng.multinomial(144,np.ones(144)/144,size=5000)@by
    means = sim[:,:15]/sim[:,15:]
    intervals = {}
    for a,b in [(1,3),(1,13),(11,13),(13,14),(1,11),(3,13),(8,13),(1,14)]:
        diff = means[:,b]-means[:,a]
        intervals[MODES[a]+' a '+MODES[b]] = dict(change=float((e[pos,b]-e[pos,a]).mean()),
                 ci=np.percentile(diff,[2.5,97.5]).tolist())
    pix = {str(w):dict(videos=int((d['width']==w).sum()),
           distinct=np.median(d['pixels'][d['width']==w],0).tolist(),
           frames=float(np.median(d['count'][d['width']==w]))) for w in (108,144,216)}
    hands = defaultdict(dict)
    for i,r in enumerate(rows):
        hands[r['seed']][r['variant']] = i
    optical = {}
    for a,b in [('base','brillo'),('camara','ambos')]:
        pairs = [(h[a],h[b]) for h in hands.values() if a in h and b in h]
        u,v = np.array(pairs).T
        delta = np.abs(d['c'][u]-d['c'][v]).mean(2)
        optical[a+'-'+b] = dict(pairs=len(pairs),median_change=delta[:,:,0].mean(0).tolist(),
             masked_change=delta[:,:,1].mean(0).tolist(),timing=np.abs(s['t'][u]-s['t'][v]).mean(0).tolist())
    return dict(probes=data,intervals=intervals,pixels=pix,optical=optical)

def deliver():
    sealed()
    d,labels,_ = dataset('examen')
    source = json.loads((ROOT/'resultados.json').read_text())
    assert len(source)==1152 and len(set(r['seed'] for r in source))==144
    assert sum(bool(r['T']) for r in source)==720
    assert all(r['key']==source[i]['key'] for r,i in zip(labels,d['ix'],strict=True))
    used = [r for name in ('sensor','replica','piloto') for r in json.loads((ROOT/(name+'.json')).read_text())]
    assert not {r['sha256'] for r in source}&{r['sha256'] for r in used}
    assert not {r['seed'] for r in source}&{r['seed'] for r in used}
    with np.load(ROOT/'estimaciones.npz',allow_pickle=False) as u:
        pred = dict(u)
    out = report(d,labels,pred)
    def both(items):
        return overview(items,('49','50'))
    more = [r for r in source if (r['predictions']['50']['value'] or {}).get('branch')=='densidad 50']
    out.update(modes=MODES,summary=both(source),delta=compare(source,'50','49'),extra=both(more),
            typed={k:both([r for r in source if r['variant']==k]) for k in sorted(set(r['variant'] for r in source))},
            widths={str(w):both([r for r in source if r['width']==w]) for w in (108,144,216)},
            bytime={str(a):both([r for r in source if r['T'] and a<=r['T']<b])
                  for a,b in [(0,2),(2,3),(3,4),(4,5),(5,6),(6,8),(8,10)]},
            controls=dict(replays49=sum(bool(r['checked']) for r in source),replays50=len(more),
              unique_files=len({r['sha256'] for r in source}),maps=len(labels),
              videos=1152,hands=144,native_frames=int(d['count'].sum()),
              nominal_points=int(d['count'].sum())*(1089+153)),
            added=[dict(mano=r['seed'],escena=r['variant'],t90=r['T'],pred=r['predictions']['50']['value']['t90'],
                 error=r['predictions']['50']['error'],falso=r['predictions']['50']['fp']) for r in more])
    OUT.mkdir(exist_ok=True,parents=True)
    (HERE/'datos').mkdir(exist_ok=True)
    for folder in (OUT,HERE/'datos'):
        (folder/'Resultados50.json').write_text(json.dumps(out,ensure_ascii=False,allow_nan=False,indent=1)+'\n')
    idx = {i:j for j,i in enumerate(d['ix'])}
    with (OUT/'Mallas.csv').open('w',encoding='utf-8-sig',newline='') as stream:
        f = csv.writer(stream)
        f.writerow(['mano','sha256','escena','ancho','fps','guante','dedos','T90_simulado_s',
                    'mapa','fotogramas']+['pixeles_'+str(k) for k in SIDES]+
                    [k+'_'+q for k in ('49','50') for q in ('T90_s','valida','acierto','falso','error_s')]+
                    ['sonda_solo_positivos_'+m for m in MODES])
        for i,r in enumerate(source):
            j = idx.get(i)
            line = [r[k] for k in ('seed','sha256','variant','width','fps','glove','n','T')]+[j is not None]
            line += [d['count'][j],*d['pixels'][j]] if j is not None else [None]*6
            for arm in ('49','50'):
                u = r['predictions'][arm]
                line.extend([(u['value'] or {}).get('t90'),u['ok'],u['hit'],u['fp'],u['error']])
            line += pred['t'][j].tolist() if j is not None and r['T'] else [None]*15
            f.writerow(line)
    print(out['controls'],out['summary'])
    print('prueba en todos los positivos',out['probes']['todos']['n'])
    print(np.round(out['probes']['todos']['mae'],3).reshape(3,5))
    print(np.array(out['probes']['todos']['hits']).reshape(3,5))
    print(out['intervals'],out['pixels'])
    print('nuevas',out['added'])

if __name__=='__main__':
    deliver()

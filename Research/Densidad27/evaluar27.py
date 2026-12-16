"""Puntuación ciega y por escena de los ensayos de densidad."""
from pathlib import Path
from hashlib import sha256
import csv
import json
import sys
import numpy as np
from evaluar26 import read,performance,group_by_scene,bootstrap,error,avg,q
from confirmar26 import BINS
from relojes26 import slope,pairs,corr_stats
from combinar27 import count,labeled,bounds,ARMS
from escenas27 import SETS


def integrity(z,w):
    seen=set()
    sensors=set()
    for f in sorted(w.glob('*/truth.jsonl')):
        seeds={json.loads(line)['cfg']['seed'] for line in f.open()}
        seen.update(seeds)
    for s,(_,n,m) in SETS.items():
        rows=read(z/s/'truth.jsonl',n*m)
        seeds={r['cfg']['seed'] for r in rows.values()}
        noise={r['noiseSeed'] for r in rows.values()}
        if len(seeds)!=n or seen&seeds or sensors&noise or len(noise)!=n*m:
            raise ValueError('Escenas o ruido repetidos')
        seen.update(seeds)
        sensors.update(noise)
        if len({r['group'] for r in rows.values()})!=n:
            raise ValueError('Faltan grupos')
        for r in rows.values():
            path=z/s/'clips'/(r['key']+'.mp4')
            if sha256(path.read_bytes()).hexdigest()!=r['hash']:
                raise ValueError('Video modificado')


def timing(rows,k):
    signals=[r for r in rows if not r['control'] and r['p'].get(k) is not None]
    return avg([r['p'][k]-r['cfg']['t90'] for r in signals])


def reference(rows):
    ok=[r['p']['check'] for r in rows if r['p'].get('check') and None not in r['p']['check']]
    v=np.array(ok)
    return dict(n=len(v),initial=q(v[:,0]),gain=q(v[:,1]),projected=q(v[:,2]),
                better=int(sum(v[:,2]<v[:,0])),ratio=q(v[:,2]/np.maximum(v[:,0],1.e-8)))


def summary(rows,params,name):
    groups=group_by_scene(rows)
    if any(len(g)!=SETS[name][-1] for g in groups):
        raise ValueError('Variantes incompletas')
    def table(rs):
        return {k:dict(performance(rs,k),signed=timing(rs,k)) for k in ARMS}
    def by(fn):
        return {str(v):table([r for r in rows if fn(r)==v]) for v in sorted(set(fn(r) for r in rows))}
    sig=[r for r in rows if not r['control']]
    bins={label:table([r for r in sig if a<=r['cfg']['t90']<b]) for label,a,b in BINS}
    if any((r['p'].get('dual') is None)!=(r['p'].get('combined') is None) for r in rows):
        raise ValueError('Admisiones diferentes en comparación primaria')
    widths=[]
    inside=0
    for r in sig:
        l,h=bounds(r['p'],params)
        if l is not None:
            widths.append(h-l)
            inside+=int(l<=r['cfg']['t90']<=h)
    extra=[r for r in rows if r['p'].get('dual') is None and r['p'].get('expanded') is not None]
    report=dict(total=table(rows),cameras=by(lambda r:r['camera']),glove=by(lambda r:r['cfg']['glove']),
                neighbor=by(lambda r:r['cfg']['neighbor']),duration=bins,variant=by(lambda r:r['variant']),
                opticalOnly=performance(rows,'physical'),witness=reference(rows),
                change={m:bootstrap(groups,m,'combined') for m in ['dual','prior','noOD','noShaft']},
                extra=performance(extra,'expanded'),interval=dict(n=len(widths),inside=inside,width=q(widths)),
                fp={m:[[r['group']+1,r['variant'],r['camera']] for r in rows
                       if r['control'] and r['p'].get(m) is not None] for m in ['dual','combined','expanded']})
    if name=='examen':
        weights=np.random.default_rng(27160).multinomial(len(groups),np.full(len(groups),1/len(groups)),10000)
        report['paired']={m:dict(pairs(groups,m),slope=slope(groups,m,weights)) for m in ARMS}
        report['controlCorrelation']={m:corr_stats(groups,m,weights) for m in ['priorRaw','plainRaw','xRaw']}
    else:
        reports={}
        for v in ['falange','punta']:
            reports[v]={}
            for k in ARMS:
                delta=[abs(g[v]['p'][k]-g['limpio']['p'][k]) for g in groups
                       if all(g[tag]['p'].get(k) is not None for tag in ['limpio',v])]
                reports[v][k]=dict(n=len(delta),median=q(delta),p90=q(delta,.90))
        report['light']=reports
    return report


def export(rows,params,path):
    with path.open('w',newline='',encoding='utf-8-sig') as f:
        writer=csv.writer(f)
        writer.writerow(['escena','id','variante','camara','guante','vecino','control','T90_simulado_s',
                         'brillo_s','T26C_s','T27_s','inferior_s','superior_s','error26C_s','error27_s',
                         'sin_densidad_nueva_s','sin_testigos_nuevos_s','solo_rescate_s',
                         'rms_antes','rms_ganancia','rms_fuera_muestra','sha256'])
        for r in rows:
            c,p=r['cfg'],r['p']
            errors=[error(r,k) if p.get(k) is not None and not r['control'] else None for k in ['dual','combined']]
            writer.writerow([r['group']+1,r['key'],r['variant'],r['camera'],int(c['glove']),int(c['neighbor']),
                             int(r['control']),None if r['control'] else c['t90'],r['gloss'],p.get('dual'),
                             p.get('combined'),*bounds(p,params),*errors,p.get('noOD'),p.get('noShaft'),
                             p.get('expanded') if 'combined' not in p else None,
                             *(p.get('check') or [None]*3),r['hash']])


def evaluate(z,w,out):
    integrity(z,w)
    params=json.loads((z/'mezcla.json').read_text())
    allstats={}
    for s in ['examen','interferencia']:
        rows=labeled(z,s,read(z/s/'pred27.jsonl',count(s)))
        stats=summary(rows,params,s)
        allstats[s]=stats
        export(rows,params,out/(s.capitalize()+'.csv'))
        print(s,[(k,d['read'],d['hits'],d['mae'],d['fp']) for k,d in stats['total'].items()])
        print('Extra',stats['extra'],'cambios',stats['change'],'intervalos',stats['interval'])
        if s=='examen':
            print('Parejas',stats['paired']['dual'],stats['paired']['combined'])
    (out/'Resultados.json').write_text(json.dumps(allstats,ensure_ascii=False,allow_nan=False,indent=2)+'\n')


if __name__=='__main__':
    evaluate(*map(Path,sys.argv[1:4]))

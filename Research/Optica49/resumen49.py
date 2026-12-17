"""Comparación por mano, por cámara y por tipo de artefacto."""
import csv,json
from collections import defaultdict,Counter
import numpy as np
from base49 import ROOT,HERE,OUT,TEST,FIT,VALID,PILOT,records
from examen49 import read,sealed,ARMS
from resumen47 import summarize,compare

def overview(rows,arms=ARMS):
    result = {}
    for k in arms:
        a = summarize(rows,k)
        assert a['n']==a['silent']+a['ok']+a['fp']
        a.pop('band')
        a.pop('width')
        a['neg_fp'] = a['fp']-a['early']
        result[k] = a
    return result

def paired(rows):
    by = defaultdict(dict)
    for r in rows:
        by[r['seed']][r['variant']] = r
    out = {}
    # El par se forma solo después de que ambas lecturas independientes hayan terminado.
    for first,second in [('base','brillo'),('camara','ambos'),('base','camara'),('brillo','ambos')]:
        a = [(v[first],v[second]) for v in by.values()]
        assert all(l['T']==r['T'] and l['start']==r['start'] and l['target']==r['target'] for l,r in a)
        items = [(x['diag'],y['diag']) for x,y in a if 'raw' in x['diag'] and 'raw' in y['diag']]
        estimates = {}
        for arm in ARMS:
            p = [(x['predictions'][arm],y['predictions'][arm]) for x,y in a]
            diff = [abs(x['value']['t90']-y['value']['t90']) for x,y in p if x['ok'] and y['ok']]
            estimates[arm] = dict(common=len(diff),first_only=sum(x['ok'] and not y['ok'] for x,y in p),
               second_only=sum(y['ok'] and not x['ok'] for x,y in p),
               within025=sum(v<=.25 for v in diff),median=float(np.median(diff)) if diff else None,
               mean=float(np.mean(diff)) if diff else None)
        def gap(a,b):
            return np.mean(np.abs(np.array(a)-np.array(b)))
        u = np.array([[gap(x['raw'],y['raw']),gap(x['raw'],y['clean']),gap(x['raw'],x['clean']),
                     gap(x['clean'],y['clean'])] for x,y in items])
        n = len(u)
        draws = np.random.default_rng(4912).integers(0,n,(5000,n))
        delta = (u[:,1]-u[:,0])[draws].mean(1)
        out[first+'-'+second] = dict(pairs=len(a),both_maps=n,raw=u[:,0].mean(),
              corrected=u[:,1].mean(),cost=u[:,2].mean(),both_corrected=u[:,3].mean(),
              improved=int((u[:,1]<u[:,0]).sum()),delta_ci=np.percentile(delta,[2.5,97.5]).tolist(),
              timing=estimates)
    return out

def report(rows):
    pos = [r for r in rows if r['T']]
    sites = [r['site'] for r in rows if r['site']]
    new = [r for r in rows if not r['predictions']['48T']['value'] and r['predictions']['49']['value']]
    revised = [r for r in rows if (r['predictions']['49']['value'] or {}).get('ajuste49') is not None]
    suppressed = [r for r in pos if not r['predictions']['49']['value']]
    def sub(a):
        return overview(a,('48T','49T','bruto','49'))
    return dict(hands=len(set(r['seed'] for r in rows)),summary=overview(rows),
        differences={k:compare(rows,k,'48T') for k in ARMS[1:]},
        corrected_vs_raw=compare(rows,'49','bruto'),vs48C=compare(rows,'49','48C'),
        added=sub(new),changed=sub(revised),replayed=sum(bool(r['checked']) for r in rows),
        sites=dict(total=len(sites),correct=sum(q['correct'] for q in sites),
                   neighbor=sum(q['neighbor'] for q in sites),onset_mae=float(np.mean([q['onset'] for q in sites]))),
        causes=dict(Counter(r['diag']['motivo'] for r in suppressed)),
        fp_sources=dict(Counter(r['source']+'-'+r.get('variant',r['group']) for r in rows if r['predictions']['49']['fp'])),
        by={k:{str(v):sub([r for r in rows if r[k]==v]) for v in sorted({r[k] for r in rows},key=str)}
            for k in ('group','glove','n','neighbor','spec','variant','profile') if all(k in r for r in rows)},
        time={str(x):sub([r for r in pos if x<=r['T']<y])
                for x,y in ((0,2),(2,3),(3,4),(4,5),(5,6),(6,8),(8,10))})

def export(rows):
    with (OUT/'Por-video.csv').open('w',encoding='utf-8-sig',newline='') as dst:
        f = csv.writer(dst)
        f.writerow(['mano','archivo','sha256','serie','escena','variante','perfil','guante','dedos',
                'vecino','reflejo','fps','t0_sim_s','t90_sim_s','revision49','sitio49','cuadros_releidos49']+
                [k+'_'+s for k in ARMS for s in ['t90_s','emision_s_desde_t0_sim','estado','error_s','acierto','rama']])
        for r in rows:
            row = [r.get(k) for k in ('seed','key','sha256','source','group','variant','profile','glove','n','neighbor',
                                        'spec','fps','start','T')]
            row.extend([r['diag']['motivo'],(r['site'] or {}).get('correct'),r['checked']])
            for k in ARMS:
                p = r['predictions'][k]
                e = p['value'] or {}
                state = 'prematuro' if p['early'] else 'falso' if p['fp'] else 'válido' if p['ok'] else 'abstención'
                row.extend([e.get('t90'),e['at']-r['start'] if e else None,state,p['error'],p['hit'],e.get('branch')])
            f.writerow(row)

def audit(groups):
    known = {}
    summary = {}
    for k,rows in groups.items():
        keys = {r['key'] for r in rows}
        hands = {r['seed'] for r in rows}
        hashes = {r['sha256'] for r in rows}
        assert len(keys)==len(rows)
        for v in known.values():
            assert not (v[0]&keys or v[1]&hands or v[2]&hashes),k
        known[k] = (keys,hands,hashes)
        summary[k] = dict(hands=len(hands),clips=len(rows),unique_files=len(hashes))
    return summary

def main():
    sealed()
    groups = {k:read(k) for k in TEST}
    allrows = sum(groups.values(),[])
    assert len(allrows)==3696 and len({r['seed'] for r in allrows})==1032
    assert sum(bool(r['T']) for r in allrows)==2040
    for r in allrows:
        assert bool(r['predictions']['49']['value'])==bool(r['checked'])
    integrity = audit({k:[r for _,r in records(v)] for k,v in
             [('ajuste',FIT),('desarrollo',VALID),('piloto',(PILOT,))]}|groups)
    result = {k:report(rows) for k,rows in groups.items()}
    result.update(total=report(allrows),pares=paired(groups['sensor']),integridad=integrity)
    OUT.mkdir(exist_ok=True,parents=True)
    (HERE/'datos').mkdir(exist_ok=True)
    for folder in (OUT,HERE/'datos'):
        (folder/'Resultados49.json').write_text(json.dumps(result,indent=1,ensure_ascii=False,allow_nan=False)+'\n')
    export(allrows)
    print('Comprobaciones',integrity)
    print('49 frente a 48T',result['total']['differences']['49'])

if __name__=='__main__':
    main()

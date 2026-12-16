"""Informes de los dos bancos. Ninguna función de este archivo ajusta redes o filtros."""
from collections import Counter
import csv
import json
import math
from pathlib import Path
import sys
from evaluar26 import (COUNTS,avg,bootstrap,contrasts,error,group_by_scene,
                       join,performance,q,read,split_check)


def calibration(rows):
    ratios = sorted(error(r,'value')/r['p']['scale'] for r in rows
                    if not r['control'] and 'value' in r['p'])
    rank = math.ceil(.90*(len(ratios)+1))
    if rank>len(ratios):
        raise ValueError('Calibración insuficiente')
    return dict(n=len(ratios),rank=rank,factor=ratios[rank-1])


def bounds(p,factor):
    radius = factor*p['scale']
    return max(0.,p['value']-radius),p['value']+radius


def interval(rows,factor):
    width,ok = [],0
    for row in rows:
        p = row['p']
        if 'value' not in p or row['control']:
            continue
        lo,hi = bounds(p,factor)
        width.append(hi-lo)
        ok += int(lo<=row['cfg']['t90']<=hi)
    return dict(n=len(width),inside=ok,medianWidth=q(width))


def category(r):
    t = r['cfg']['t90']
    return '<3' if t<3 else '3–4' if t<4 else '4–5' if t<5 else '5–6' if t<6 else '≥6'


def report(rows,factor):
    groups = group_by_scene(rows)
    if any(len(g)!=10 for g in groups):
        raise ValueError('Serie incompleta')
    methods = ['old','value','extended']
    ablations = ['single','independent','net']
    both = [r for r in rows if all(r['p'].get(k) is not None for k in
                                    ['old','value']+ablations) and not r['control']]
    diagnostics = {k:performance(both,k) for k in methods[:2]+ablations}
    ratio = [r['p']['stretch']/r['p']['net'] for r in both]
    diff = [abs(r['p']['stretch']-1.2*r['p']['net']) for r in both]
    rescued = [r for r in rows if r['p']['old'] is None and 'extended' in r['p']]
    def by(fn,rs=rows):
        return {str(label):{k:performance([r for r in rs if fn(r)==label],k) for k in methods}
                for label in sorted(set(map(fn,rs)))}
    return dict(total={k:performance(rows,k) for k in methods},
                change=bootstrap(groups,'old','value'),rescue=performance(rescued,'extended'),
                paired=diagnostics,segments=by(category,[r for r in rows if not r['control']]),
                variant=by(lambda r:r['variant']),glove=by(lambda r:r['cfg']['glove']),
                neighbor=by(lambda r:r['cfg']['neighbor']),camera=by(lambda r:r['camera']),
                rejected=dict(Counter(r['why'] for r in rows if 'value' not in r['p'] and not r['control'])),
                interval=interval(rows,factor),stretch=dict(medianRatio=q(ratio),medianError=q(diff)),
                contrasts={k:contrasts(groups,k,['old','value']) for k in methods[:2]+ablations})


def export(rows,factor,output):
    with (output/'Resultados.csv').open('w',newline='',encoding='utf-8-sig') as f:
        w = csv.writer(f)
        w.writerow(['banco','escena','id','variante','camara','guante','vecino','control',
                    'T90_simulado_s','brillo_s','T25_s','T26_s','inferior_s','superior_s',
                    'error25_s','error26_s','solo_rescate_s','motivo25','sha256'])
        for s,rs in rows.items():
            for r in rs:
                p,c = r['p'],r['cfg']
                lo,hi = bounds(p,factor) if 'value' in p else (None,None)
                errors = [error(r,k) if p.get(k) is not None and not r['control'] else None for k in ('old','value')]
                w.writerow([s,r['group']+1,r['key'],r['variant'],r['camera'],int(c['glove']),int(c['neighbor']),
                            int(r['control']),None if r['control'] else c['t90'],r['gloss'],p['old'],p.get('value'),
                            lo,hi,*errors,p.get('extended') if p['old'] is None else None,r['why'],r['hash']])


def evaluate(root,output):
    split_check(root)
    cal = calibration(join(root,'calibrar'))
    out = dict(calibration=cal)
    allrows = {}
    for s in ('prueba','externo'):
        rows = join(root,s)
        earlier = read(root/s/'anterior.jsonl',COUNTS[s][1])
        for r in rows:
            base = earlier[r['key']]
            if base['hash']!=r['hash'] or base['old']!=r['p']['old']:
                raise ValueError('Referencia inconsistente')
            r['why'] = base['why']
        allrows[s] = rows
        out[s] = report(rows,cal['factor'])
        print(s,out[s]['total'],out[s]['change'],out[s]['interval'])
        for k in ['old','value','independent','single']:
            print(k,out[s]['paired'][k]['mae'],[v['medianAbs'] for v in out[s]['contrasts'][k].values()])
    output.mkdir(exist_ok=True,parents=True)
    export(allrows,cal['factor'],output)
    (output/'Metricas.json').write_text(json.dumps(out,indent=2,ensure_ascii=False,allow_nan=False)+'\n')


if __name__=='__main__':
    evaluate(Path(sys.argv[1]),Path(sys.argv[2]))

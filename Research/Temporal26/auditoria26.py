"""Última evaluación con 120 escenas. El filtro cromático se aplica a toda la serie."""
from pathlib import Path
import csv
import sys
import json
import joblib
import torch
from tonos26 import COUNTS,KEYS,run,predictions,predict
from evaluar26 import join,performance,contrasts,bootstrap,group_by_scene,split_check,error
from resultados26 import calibration,interval,bounds
from confirmar26 import BINS

COUNTS['auditoria']=(120,1440)
ALL=(*KEYS,'safe')


def guard(p,limit):
    if p.get('tone') is None or not p.get('chromatic',0.)>limit:
        return {}
    return dict(safe=p['tone'],uncertainty=.35+p['spread']+.25*abs(p['tone']-p['net']))


def convert(p):
    return dict(value=p['safe'],scale=p['uncertainty'])


def calibratable(rows):
    return [dict(r,p=convert(r['p'])) for r in rows if 'safe' in r['p']]


def load(root,s,limit):
    rows=join(root,s,'tono')
    for r in rows:
        p=r['p']
        p.update(guard(p,limit))
    return rows


def describe(rows):
    return {k:performance(rows,k) for k in ALL}


def analyze(rows,cal):
    common=[r for r in rows if r['p']['old'] is not None and 'safe' in r['p']]
    new=[r for r in rows if r['p']['old'] is None and 'safe' in r['p']]
    lost=[r for r in rows if r['p']['old'] is not None and 'safe' not in r['p']]
    groups=group_by_scene(rows)
    if len(groups)!=120 or any(len(g)!=12 for g in groups):
        raise ValueError('Faltan parejas')
    def by(fn):
        return {str(k):describe([r for r in rows if fn(r)==k]) for k in sorted(set(map(fn,rows)))}
    bins={name:describe([r for r in rows if not r['control'] and lo<=r['cfg']['t90']<hi]) for name,lo,hi in BINS}
    fp={k:[[r['group']+1,r['variant'],r['camera']] for r in rows
           if r['control'] and r['p'].get(k) is not None] for k in ALL}
    return dict(total=describe(rows),common=describe(common),extra=describe(new),lost=describe(lost),
                falsePositives=fp,delta={k:bootstrap(groups,'old',k) for k in ALL[1:]},
                paired={k:contrasts(groups,k,['old','safe']) for k in ['old','safe']},
                available={k:contrasts(groups,k,[k]) for k in ALL},
                calibration=cal,interval=interval(calibratable(rows),cal['factor']),
                camera=by(lambda r:r['camera']),variant=by(lambda r:r['variant']),duration=bins,
                glove=by(lambda r:r['cfg']['glove']),neighbor=by(lambda r:r['cfg']['neighbor']))


def export(rows,cal,dst):
    with (dst/'Auditoria.csv').open('w',newline='',encoding='utf-8-sig') as f:
        w=csv.writer(f)
        w.writerow(['escena','id','perfil','guante','vecino','variante','control','T90_simulado_s','brillo_s',
                    'T25_s','T26A_s','T26B_s','T26C_s','T26D_s','T26E_s','inferior26E_s','superior26E_s',
                    'error25_s','error26E_s','sha256'])
        for r in rows:
            c,p=r['cfg'],r['p']
            lo,hi=bounds(convert(p),cal['factor']) if 'safe' in p else (None,None)
            err=[error(r,k) if not r['control'] and p.get(k) is not None else None for k in ('old','safe')]
            w.writerow([r['group']+1,r['key'],r['camera'],int(c['glove']),int(c['neighbor']),
                        r['variant'],int(r['control']),None if r['control'] else c['t90'],r['gloss'],
                        *[p.get(k) for k in ALL],lo,hi,*err,r['hash']])


def evaluate(root,dst):
    split_check(root)
    _,limit=joblib.load(root/'cromatico.joblib')
    cal=calibration(calibratable(load(root,'calibrar',limit)))
    rows=load(root,'auditoria',limit)
    data=analyze(rows,cal)
    export(rows,cal,dst)
    (dst/'Auditoria.json').write_text(json.dumps(data,indent=2,ensure_ascii=False,allow_nan=False)+'\n')
    (root/'intervaloE.json').write_text(json.dumps(cal)+'\n')
    for k,d in data['total'].items():
        print(k,d)
    print('Comunes',data['common']['old'],data['common']['safe'])
    print('Pares',data['paired']['safe'],data['delta']['safe'],data['interval'])
    print('Nulos',data['falsePositives']['safe'])


if __name__=='__main__':
    torch.set_num_threads(4)
    root,dst=map(Path,sys.argv[1:3])
    if '--generar' in sys.argv:
        run(root,'auditoria')
        for s in ('calibrar','auditoria'):
            predictions(root,s)
            predict(root,s)
    evaluate(root,dst)

"""Resultados por video, ventanas de tiempo y contraste emparejado por mano."""
from collections import Counter
import csv
import json
from pathlib import Path
import numpy as np
from banco43 import ROOT,save
from replica43 import DEST
from confirmacion43 import DEST as LAST

OUT = Path(__file__).resolve().parents[3]/'outputs'/'Capilar-43'


def get(path):
    return json.loads(path.read_text())


def error(r,m,margin=None):
    p = r['predictions'][m]
    if p['ok'] and (margin is None or p['late']<=margin+1.e-7):
        return p['error']


def metrics(rows,m,margin=None):
    p = [r['predictions'][m] for r in rows]
    n = sum(bool(r['T']) for r in rows)
    ok = [z for z in p if z['ok'] and (margin is None or z['late']<=margin+1.e-7)]
    err = np.array([q['error'] for q in ok])
    # Para las ventanas, contar solo los cierres prematuros entre los casos con T90.
    fp = [r for r in rows if r['predictions'][m]['fp'] and (margin is None or r['T'])]
    return dict(n=len(p),positive=n,negative=len(p)-n,accepted=len(ok),fp=len(fp),
                fp_hands=len(set(r['seed'] for r in fp)),early=sum(v['early'] for v in p),
                hits=int((err<.50).sum()),large=int((err>=1.).sum()),
                mae=float(err.mean()) if len(err) else None,median=float(np.median(err)) if len(err) else None,
                wait=float(np.median([q['late'] for q in ok])) if ok else None,
                interval=sum(q['error']<=q['value']['interval'] for q in ok),
                span=float(np.median([q['value']['interval']*2 for q in ok])) if ok else None,
                wrong_state=sum(q['wrong_state'] for q in p) if margin is None else None)


def compare(rows,a,b):
    hands,ids = np.unique([r['seed'] for r in rows],return_inverse=True)
    idx = np.random.default_rng(43072).integers(len(hands),size=(5000,len(hands)))
    def grouped(values):
        return np.bincount(ids,weights=np.asarray(values,dtype=float))
    def estimate(num,den):
        u,v = grouped(num),grouped(den)
        top,bot = u[idx].sum(1),v[idx].sum(1)
        if v.sum()<=0:
            return None
        return [float(u.sum()/v.sum()),*np.quantile(top[bot>0]/bot[bot>0],[.025,.975]).tolist()]
    def state(k,m):
        return np.array([int(r['predictions'][m][k]) for r in rows])
    both = (state('ok',a)*state('ok',b)).astype(bool)
    positive = [bool(r['T']) for r in rows]
    out = dict(common=int(both.sum()),lost=int(state('ok',a).sum()-both.sum()),
               added=int(state('ok',b).sum()-both.sum()),
               new_fp=int((state('fp',b)*(1-state('fp',a))).sum()),
               removed_fp=int((state('fp',a)*(1-state('fp',b))).sum()))
    for k in ('ok','hit','fp'):
        out[k] = estimate(100.*(state(k,b)-state(k,a)),positive if k!='fp' else np.ones(len(rows)))
    ea,eb = [np.array([(error(r,m) or 0.) for r in rows])*both for m in (a,b)]
    out['mae'] = estimate(eb-ea,both)
    out['shared'] = [float(z.sum()/both.sum()) for z in (ea,eb)] if any(both) else None
    out['common_hits'] = [int(((z<.5)&both).sum()) for z in (ea,eb)]
    return out


def section(rows):
    modes = list(rows[0]['predictions'])
    result = {}
    groups = {'total':rows,'continuo':[r for r in rows if r['group']=='normal'],
              'mas10':[r for r in rows if r['T'] and r['T']>10],
              'hasta10':[r for r in rows if r['T'] and r['T']<=10],
              'retoma':[r for r in rows if r['group']=='retoma'],
              'supera':[r for r in rows if r['group']=='supera'],
              'parcial':[r for r in rows if r['group']=='parcial'],
              'control':[r for r in rows if r['group']=='control'],
              'algebraica':[r for r in rows if r['alt']],
              'guante':[r for r in rows if r['glove']],
              'varios':[r for r in rows if r['multi']]}
    for key,sub in groups.items():
        if not sub:
            continue
        result[key] = {m:metrics(sub,m) for m in modes}
        if key in ('total','continuo','mas10'):
            positives = [r for r in sub if r['T']]
            for k in (1,3,4.5,10):
                result[key+'_'+str(k)] = {m:metrics(positives,m,k) for m in modes}
    return dict(metrics=result,compare={m:compare(rows,'41C',m) for m in modes[1:]},
                versus43=compare(rows,'43','43+') if '43+' in modes else None,
                failures=[dict(seed=r['seed'],group=r['group'],model=m,level=r['level'],
                               at=r['predictions'][m]['value']['at']) for r in rows
                          for m in modes if r['predictions'][m]['fp']])


def write(rows):
    header = ['ensayo','mano_sintetica','escena','grupo','lector','retirada_s','T90_verdadero_s',
              'T90_emitido_s','confirmacion_s','valido','error_absoluto_s','error_menor_05','falso_cierre',
              'prematuro','estado_falso_alguna_vez','demora_post_T90_s','semiancho_s','motivo']
    with (OUT/'Mediciones43.csv').open('w',encoding='utf-8-sig',newline='') as f:
        w = csv.writer(f,delimiter=';')
        w.writerow(header)
        for trial,items in rows:
            for r in items:
                for m,p in r['predictions'].items():
                    v = p['value'] or {}
                    values = [trial,r['seed'],r['key'],r['group'],m,r['start'],r['T'],v.get('t90'),
                              v.get('at'),int(p['ok']),p['error'],int(p['hit']),int(p['fp']),
                              int(p['early']),int(p['wrong_state']),p['late'],v.get('interval'),p['reason']]
                    w.writerow([str(round(x,6)).replace('.',',') if isinstance(x,float) else x for x in values])


def audits(root):
    x = get(root/'pares.json')
    y = get(root/'relectura.json')
    return dict(common=len(x),same=sum(z['same'] for z in x),frames=sum(z['frames'] for z in x),
                emitted=len(y),**{k:sum(z[k] for z in y) for k in ('matches','shortened','tail')})


def run():
    OUT.mkdir(exist_ok=True,parents=True)
    data = get(ROOT/'cierres.json')
    rows = [r for r in data if r['bank']=='examen']
    soft = [r for r in data if r['bank']=='suave']
    replica = get(DEST/'cierres.json')
    final = get(LAST/'cierres.json')
    pooled = [dict(r,predictions={k:r['predictions'][k] for k in ('41C','43')})
              for r in data+replica+final]
    report = dict(main=section(rows),smooth=section(soft),replica=section(replica),
                  last=section(final),pooled=section(pooled),
                  signal=get(ROOT/'senales.json'),copy=get(ROOT/'copia_resumen.json'),
                  checks=[audits(ROOT),audits(DEST),audits(LAST)],selection=get(ROOT/'seleccion.json'),
                  training=get(ROOT/'formacion.json'))
    save(ROOT/'Resultados43.json',report)
    write([('examen',rows),('suave',soft),('replica',replica),('confirmacion',final)])


if __name__=='__main__':
    run()

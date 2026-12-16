"""Control de la segunda iteración. La selección de salida se hace sin rótulos."""
import csv

from pathlib import Path
import json
import sys
import numpy as np
import torch
from lector26 import bundle,infer,run
from evaluar26 import (COUNTS,read,join,split_check,group_by_scene,
                       performance,contrasts,error,bootstrap)
from resultados26 import calibration,bounds,interval

COUNTS.update(luces=(320,1600),replica=(96,960))
ARM = ('old','value','candidate')
BINS = (('0–3',0.,3.),('3–4',3.,4.),('4–5',4.,5.),('5–6',5.,6.),('6+',6.,np.inf))


def decide(p,conditional):
    if p.get('value') is None:
        return dict(reason='sin soporte')
    old = p['old']
    a = p['net']
    result = dict(conditional=conditional['net'])
    # Ante una discrepancia extrema de escala, suspender antes de promediar.
    if abs(old-a)>1. and max(old,a)>2*min(old,a):
        return dict(result,reason='discordancia')
    t = .75*conditional['net']+.25*p['value']
    uncertainty = .35+conditional['spread']+.25*abs(conditional['net']-p['value'])
    return dict(result,candidate=t,risk=uncertainty,reason='cifra')


def predict(root,s):
    old = read(root/s/'pred.jsonl',COUNTS[s][1])
    with np.load(root/(s+'.npz')) as regular,np.load(root/'espectral'/(s+'.npz')) as light:
        if not all(np.array_equal(regular[k],light[k]) for k in ('keys','hashes')):
            raise ValueError('Orden de series distinto')
        spectra = infer(light['x'],bundle(root/'espectral'))[0]
        duration = infer(regular['x'],bundle(root/'duracion'))[0]
        keys = regular['keys']
        if len(keys)!=len(set(keys)) or len(keys)!=len(duration) or len(keys)!=len(spectra):
            raise ValueError('Caché incompleta')
        for k,h,sp,c in zip(keys,regular['hashes'],spectra,duration):
            p = old[k]
            if p['hash']!=h:
                raise ValueError('SHA-256')
            if p.get('value') is not None:
                p.update(spec=sp['net'],conditionalCurve=c['curve'])
            p.update(decide(p,c))
    with (root/s/'segunda.jsonl').open('x') as file:
        for row in old.values():
            print(json.dumps(row,allow_nan=False),file=file)


def calib_rows(rows):
    return [dict(r,p=dict(value=r['p']['candidate'],scale=r['p']['risk'])) for r in rows
            if 'candidate' in r['p']]


def describe(rs,methods=ARM):
    return {k:performance(rs,k) for k in methods}


def compare(rows,factor):
    scenes = group_by_scene(rows)
    if any(len(g)!=10 for g in scenes):
        raise ValueError('Escena incompleta')
    both = [r for r in rows if 'candidate' in r['p'] and not r['control']]
    n = sum(not r['control'] for r in rows)
    per= {}
    for desc,fn in [('camara',lambda r:r['camera']),('guante',lambda r:r['cfg']['glove']),
                    ('vecino',lambda r:r['cfg']['neighbor']),('variante',lambda r:r['variant'])]:
        per[desc]={str(z):describe([r for r in rows if fn(r)==z]) for z in sorted(set(map(fn,rows)))}
    signals = [r for r in rows if not r['control']]
    per['duracion'] = {name:describe([r for r in signals if lo<=r['cfg']['t90']<hi]) for name,lo,hi in BINS}
    contrasts_all={k:contrasts(scenes,k,ARM) for k in (*ARM,'spec','conditional')}
    veto = [r for r in rows if r['p'].get('reason')=='discordancia']
    return dict(scenes=len(scenes),signals=n,total=describe(rows,(*ARM,'spec','conditional')),
                common=describe(both,(*ARM,'spec','conditional')),veto=describe(veto),
                change=bootstrap(scenes,'old','candidate'),interval=interval(calib_rows(rows),factor),
                by=per,contrasts=contrasts_all)


def export(rows,factor,path):
    with path.open('w',newline='',encoding='utf-8-sig') as f:
        w = csv.writer(f)
        w.writerow(['escena','id','camara','guante','vecino','variante','control','t90_s','brillo_s',
                    'T25_s','T26A_s','T26B_s','inferior_s','superior_s','error25_s','error26A_s','error26B_s',
                    'motivo','sha256'])
        for r in rows:
            c,p = r['cfg'],r['p']
            lo,hi = bounds(dict(value=p['candidate'],scale=p['risk']),factor) if 'candidate' in p else (None,None)
            err = [error(r,k) if p.get(k) is not None and not r['control'] else None for k in ARM]
            w.writerow([r['group']+1,r['key'],r['camera'],int(c['glove']),int(c['neighbor']),r['variant'],
                        int(r['control']),None if r['control'] else c['t90'],r['gloss'],*[p.get(k) for k in ARM],
                        lo,hi,*err,p.get('reason','sin soporte'),r['hash']])


def evaluate(root,output):
    split_check(root)
    cal = calibration(calib_rows(join(root,'calibrar','segunda')))
    out = dict(calibration=cal)
    for s in ['piloto','prueba','externo','replica']:
        rows = join(root,s,'segunda')
        a = compare(rows,cal['factor'])
        out[s] = a
        print(s,[(k,v['read'],v['hits'],v['mae'],v['fp']) for k,v in a['total'].items()])
        if s=='replica':
            export(rows,cal['factor'],output/'Replica.csv')
            print('Intervalo',a['interval'],a['change'])
            for k in ARM:
                print(k,a['contrasts'][k]['rapido-lento'],a['contrasts'][k]['otroRapido-otroLento'])
    (output/'Replica.json').write_text(json.dumps(out,indent=2,ensure_ascii=False,allow_nan=False)+'\n')
    (root/'intervalos.json').write_text(json.dumps(dict(A=calibration(join(root,'calibrar')),B=cal))+'\n')


if __name__=='__main__':
    torch.set_num_threads(4)
    w,dst = map(Path,sys.argv[1:3])
    if '--generar' in sys.argv:
        run(w,'replica')
        for split in ('piloto','calibrar','prueba','externo','replica'):
            predict(w,split)
    evaluate(w,dst)

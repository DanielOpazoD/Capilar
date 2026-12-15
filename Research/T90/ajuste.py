"""Comparador experimental. Exclusivo para la simulación, jamás se invoca en la app."""
from pathlib import Path
import argparse
import csv
from concurrent.futures import ThreadPoolExecutor
import json
import os
import subprocess
from statistics import mean, median, stdev
from desglose import ROOT, OUT
import numpy as np
from scipy.optimize import least_squares

def fit(samples, current):
    # 0 es el primer movimiento estimado. Nunca inventar observaciones tapadas.
    a = np.asarray(samples)
    x, rgb = a[:,0], a[:,1:]
    assert (x>=0).all() and (np.diff(x)>0).all()
    tail = np.median(rgb[x>=x[-1]-0.38], axis=0)
    v = rgb[0]-tail
    if v@v < 1e-8:
        return None,None,False
    y = (rgb-tail)@v/(v@v)
    idx = x>=x[-1]-max(1,0.5*current)
    slope = abs(float(np.polyfit(x[idx],y[idx],1)[0])) if idx.sum()>=2 else None
    def residual(par):
        b, amplitude, t90, p = par
        return b + amplitude * (10**(-(x/t90)**p)) - y
    # No se da al ajuste ni la retirada real ni el parámetro del generador.
    result = least_squares(residual, [0,1,np.clip(current,.11,11.9),1],
                           bounds=([-np.inf,0,.1,.5],[np.inf,np.inf,12,2.5]),
                           loss='soft_l1',f_scale=.03, max_nfev=300)
    if not result.success or not np.isfinite(result.x).all():
        return None,slope,False
    b, amplitude, t90, p = map(float,result.x)
    near = min(t90-.1,12-t90,p-.5,2.5-p,amplitude) < .001
    return t90,slope,near

def batch(paths):
    exe=OUT/'Series.app/Contents/MacOS/Series'
    cp=subprocess.run([exe,*paths],check=True,capture_output=True,text=True)
    return [json.loads(r) for r in cp.stdout.splitlines()]

def evaluate(root, pred, groups, name):
    rows=[]
    for group in groups:
        with (root/(group+'.csv')).open() as f:
            labels={r['id']:r for r in csv.DictReader(f)}
        with (pred/(group+'.jsonl')).open() as f:
            outcomes={r['id']:r for r in map(json.loads,f)}
        assert labels.keys()==outcomes.keys()
        selected=[k for k,d in outcomes.items() if 'seconds' in d and labels[k]['expected']=='1']
        paths=[root/group/(k+'.mp4') for k in selected]
        with ThreadPoolExecutor(int(os.getenv('THREADS',4))) as pool:
            results=pool.map(batch,[paths[j:j+20] for j in range(0,len(paths),20)])
            vectors=[r for b in results for r in b]
        assert [r['id'] for r in vectors]==selected
        for v in vectors:
            k=v['id']
            assert abs(v['actual']-outcomes[k]['seconds']) < 1e-9
            ref=float(labels[k]['t90'])-1/float(labels[k]['fps'])
            model,slope,bound=fit(v['observed'], v['actual'])
            lo,hi=v['observed'][0][0],v['observed'][-1][0]
            usable=model is not None and not bound and lo<=model<=hi
            rows.append(dict(lote=group,id=k,ref_s=ref,actual_s=v['actual'],ajuste_s=model,
                             pendiente_abs=slope,frontera=int(bound),hasta_s=hi,
                             acotado_s=model if usable else v['actual'],usa_ajuste=int(usable)))
    with (OUT/(name+'-ajuste.csv')).open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=rows[0],lineterminator='\n')
        w.writeheader()
        w.writerows(rows)
    for label, subset in [('total',rows),('rapido',[r for r in rows if r['ref_s']<.8]),
                          ('lento',[r for r in rows if r['ref_s']>=2.5]),
                          ('pasa_pendiente',[r for r in rows if r['pendiente_abs'] is not None and r['pendiente_abs']<.025])]:
        cases=[r for r in subset if r['ajuste_s'] is not None]
        print(name,label,len(cases),'de',len(subset),'en frontera',sum(r['frontera'] for r in cases))
        for key in ('actual_s','ajuste_s','acotado_s'):
            errors=[r[key]-r['ref_s'] for r in cases]
            if errors:
                print(key,'sesgo, MAE, DE, >0,5 s',*[round(y,4) for y in [mean(errors),mean(map(abs,errors)),
                      stdev(errors) if len(errors)>1 else float('nan')]],sum(abs(y)>.5 for y in errors))

if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('videos',type=Path,help='directorio con MP4 por lote y CSV de etiquetas')
    parser.add_argument('predicciones',type=Path,help='directorio de los JSONL del motor')
    parser.add_argument('serie',choices=['5','6','colas'])
    args=parser.parse_args()
    evaluate(args.videos,args.predicciones,['colas'] if args.serie=='colas' else ['banco'+args.serie,'sala'+args.serie,'campo'+args.serie],
             'serie'+args.serie)

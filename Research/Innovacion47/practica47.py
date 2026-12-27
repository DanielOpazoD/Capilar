"""Evaluar la utilidad dentro del plazo, con los mismos videos y sin premiar respuestas tardías."""
import csv,json
from concurrent.futures import ProcessPoolExecutor
import numpy as np
import torch
from banco47 import OUT,ROOT,save,curve
from banco45 import load_track
from mapa47 import MAP,HANDS
from plazo47 import WINDOW,SEEDS
from examenB45 import isolated
from resumen47 import compare,summarize
from ensayo47 import report
from seguimiento47 import packet,predict,predict_advance

def read_rows():
    data = []
    for folder,ids in [(MAP,HANDS),(WINDOW,SEEDS)]:
        for seed in ids:
            for r in json.loads((folder/f'{seed}.json').read_text()):
                data.append(dict(r,series=folder.name))
    assert len(data)==len({a['key'] for a in data})==960
    assert len({a['seed'] for a in data})==240
    return data

def forecast(r):
    torch.set_num_threads(1)
    z = load_track(ROOT/r['series']/(r['key']+'.npz'))
    s = packet(z,r['start']+10.)
    f = predict_advance(s,predict(s))
    out = {}
    # Solo se puntúan las predicciones que ya vencieron dentro del plazo.
    for h in (1,2,4):
        points = []
        for a in f:
            t = a['at']-r['start']
            if t+h>10.+1.e-7 or (r['T'] is not None and t>=r['T']):
                continue
            p = a['future'][str(h)]
            d = 100.*float(curve(t,r)-curve(t+h,r))
            event = float(r['T'] is not None and t<r['T']<=t+h)
            v,w = p['points']
            x,y = p['crossing']
            points.append([abs(d),abs(w-d),abs(v-d),event,(y-event)**2,(x-event)**2,event])
        if points:
            out[f'antes_{h}'] = dict(n=len(points),means=np.mean(points,0).tolist())
    return out

def evaluate(rows,limit):
    for r in rows:
        r['predictions'] = {k:isolated(v,r) for k,v in r['cuts'][str(limit)].items()}
    d = {}
    for key,subset in [('todos',rows),('guante',[r for r in rows if r['glove']]),
                       ('sin_guante',[r for r in rows if not r['glove']]),
                       ('tres_dedos',[r for r in rows if r['n']==3]),
                       ('pausa',[r for r in rows if r['group']=='retoma']),
                       ('continuo',[r for r in rows if r['group']=='normal'])]:
        valid = [r for r in subset if r['T'] is not None and r['T']<=limit]
        arm = {k:summarize(subset,k) for k in ('46','47')}
        for k,p in arm.items():
            p['cruces_antes_o_en_limite'] = len(valid)
            p['cruces_despues'] = p['yes']-len(valid)
            p['sin_cruce'] = len(subset)-p['yes']
            p['negativos_con_cierre'] = p['fp']-p['early']
        d[key] = dict(arms=arm,delta=compare(subset,'47'))
    for bank in ('mapa','plazo'):
        expected = json.loads((ROOT/bank/'resumen.json').read_text())
        expected = expected.get('cuts',expected)[str(limit)]
        for k in ('46','47'):
            p = summarize([r for r in rows if r['series']==bank],k)
            assert all(p[f]==expected[k][f] for f in ('ok','fp','early'))
    paired = {}
    for k in ('46','47'):
        a = [r['predictions'][k] for r in rows if r['series']=='mapa' and r['group']=='normal']
        clean,spec = a[::2],a[1::2]
        diff = [abs(v['value']['t90']-w['value']['t90']) for v,w in zip(clean,spec,strict=True) if v['ok'] and w['ok']]
        paired[k] = dict(n=len(clean),without=sum(q['ok'] for q in clean),with_glare=sum(q['ok'] for q in spec),
            same=len(diff),difference_med=float(np.median(diff)) if diff else None,
            shift_half=sum(q>=.50 for q in diff))
    d['reflejo_aislado'] = paired
    return d

def main():
    rows = read_rows()
    out = {}
    with (OUT/'Ventana.csv').open('w',encoding='utf-8-sig',newline='') as f:
        w = csv.writer(f)
        w.writerow(['serie','mano','video','escenario','guante','dedos','reflejo_movil','limite_s','t90_simulado_s',
                    'nivel_detencion','motor','t90_modelo_s','emision_desde_retirada_s','error_abs_s','resultado'])
        for limit in (8,10):
            out[str(limit)] = evaluate(rows,limit)
            print(limit,out[str(limit)]['todos'],out[str(limit)]['reflejo_aislado'],flush=True)
            for r in rows:
                for k,v in r['predictions'].items():
                    e = v['value']
                    status = ('prematuro' if v['early'] else 'falso' if v['fp'] else 'acierto' if v['hit']
                              else 'impreciso' if e else 'sin medición')
                    w.writerow([r['series'],r['seed'],r['key'],r['group'],r['glove'],r['n'],r['spec'],limit,
                       r['T'],round(1.-r['level'],2) if r['group']=='parcial' else None,k,
                       e['t90'] if e else None,e['at']-r['start'] if e else None,v['error'],status])
    with ProcessPoolExecutor(6) as pool:
        for r,a in zip(rows,pool.map(forecast,rows,chunksize=12),strict=True):
            r['advance'] = a
    out['advance'] = report(rows)
    print(out['advance'],flush=True)
    save(ROOT/'practica.json',out)

if __name__=='__main__':
    main()

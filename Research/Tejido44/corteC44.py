"""Ensayo ciego de 44 y 44C para 180 nuevas manos rápidas."""
from concurrent.futures import ProcessPoolExecutor
from hashlib import sha256
import json
import os
import time
import numpy as np
import torch
from banco44 import ROOT,save,samples
from banco43 import initial_frame,decode
from serie44 import BANK
from estable44 import read
from ventanas44 import windows,packet
from consistencia44 import gates
from comparar44 import prior
from politica44 import config,timeline
from comprobar44 import run
from comprobar40 import replay
from analizarC44 import config as fixed,inspect
from fija44 import BASE,infer
from examen44 import check,evaluate,score,metrics,compare
from espacial44 import thin,identity


def one(r):
    torch.set_num_threads(1)
    file = ROOT/BANK/'clips'/(r['key']+'.mp4')
    assert sha256(file.read_bytes()).hexdigest()==r['sha256']
    t,im,raw = decode(file)
    z = read(t,im,raw,initial_frame(file))
    seq = prior(BANK,r)
    clock = infer(z,t[-1])
    guard = gates(z,t[-1])
    p = score(r,timeline(seq,clock,guard,fixed()))
    r['predictions']['44C'] = p
    # La inyección se limita a las 36 muestras de falange del lector nuevo.
    if z and clock and clock['clock']:
        rgb = z['rgb'].copy()
        rgb[:,50:86,1] *= np.exp(-np.clip(.06*(z['at']-z['m']['onset']-1.5),0.,.12))[:,None]
        altered = dict(z,rgb=rgb)
        for m,before,after,cfg in [('44',windows(packet(z),t[-1]),windows(packet(altered),t[-1]),config()),
                                    ('44C',clock,infer(altered,t[-1]),fixed())]:
            if not before or not after or not before['clock']:
                continue
            baseline = r['predictions'][m]
            alt = score(r,timeline(seq,after,gates(altered,t[-1]),cfg))
            level = max(abs(f['d']-after['clock'][k]['d']) for k,f in before['clock'].items())
            r['test'+m] = dict(delta=level,change=baseline['value']!=alt['value'],
                         new=alt['fp'] and not baseline['fp'],lost=baseline['ok'] and not alt['ok'])
    return r


def physical(row):
    return replay(dict(row,value=row['predictions']['44']['value']),inspect,ROOT)


def run_all():
    check()
    fixed()
    start = time.monotonic()
    while len(list((ROOT/BANK/'reposo').glob('*.json')))<540:
        if time.monotonic()-start>1400:
            raise TimeoutError(BANK)
        time.sleep(4)
    assert config()['weights']==json.loads((ROOT/BANK/'ventanas/pesos.json').read_text())
    rows = list(evaluate(BANK,config()))
    assert len(rows)==540 and len(set(r['seed'] for r in rows))==180
    with ProcessPoolExecutor(int(os.getenv('NCPU','6'))) as pool:
        results = list(pool.map(one,rows))
    save(BASE/'tercero.json',results)
    report = {}
    for m in ('41C','43','44','44C'):
        v = metrics(results,m)
        report[m] = v
        print(m,v,flush=True)
        if m not in ('44','44C'):
            continue
        a = [r['test'+m] for r in results if 'test'+m in r]
        ids = [identity(r,r['predictions'][m]['value']) for r in results if r['predictions'][m]['value']]
        v['anatomy'] = dict(total=len(ids),correct=sum(i['correct'] for i in ids))
        v['attack'] = dict(delta=thin([r['delta'] for r in a]),over3=sum(r['delta']>.03 for r in a),
                 changed=sum(r['change'] for r in a),lost=sum(r['lost'] for r in a),added_fp=sum(r['new'] for r in a))
    report['comparacion'] = compare(results,'44','44C')
    save(BASE/'resultados.json',report)
    run(BASE/'tercero.json',BASE/'comprobacion44.json')
    # Aplicar los mismos cotejos a la salida 44C sin modificar las etiquetas.
    other = [dict(r,predictions={'44':r['predictions']['44C']}) for r in results]
    save(BASE/'releer.json',other)
    run(BASE/'releer.json',BASE/'comprobacionC.json',physical)


if __name__=='__main__':
    run_all()

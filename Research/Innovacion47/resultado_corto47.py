"""Prueba de 47C sin elegir la variante por video ni por desenlace."""
import csv,json
from hashlib import sha256
from concurrent.futures import ProcessPoolExecutor
import torch
import numpy as np
from banco47 import HERE,ROOT,OUT,save
from banco45 import load_track
from examenB45 import isolated
from examen47 import check
from replica_corta47 import SETS
from fechado47 import revise,weights
from resumen47 import compare,summarize

def job(pair):
    folder,seed = pair
    torch.set_num_threads(1)
    values = []
    for r in json.loads((folder/f'{seed}.json').read_text()):
        assert seed==r['seed']
        z = load_track(folder/(r['key']+'.npz'))
        for limit in ('8','10'):
            e = r['cuts'][limit]
            assert set(e)=={'46','47'}
            c = revise(e['47'],z)
            if c:
                assert e['47'] and all(c[k]==e['47'][k] for k in ('at','onset','contact'))
                assert 0<c['t90']<=c['at']-c['onset']+1.e-7
                if z is not None:
                    # El instante de la decisión puede cambiar la longitud, pero el futuro nunca la fecha.
                    stop = z['at']<=c['at']
                    copy = {k:(v[stop] if k in ('at','delta','spread','support','rgb') else v) for k,v in z.items()}
                    assert abs(revise(e['47'],copy)['t90']-c['t90'])<1.e-5
            else:
                assert not e['47']
            values.append(dict(r,limit=limit,predictions={k:isolated(v,r) for k,v in dict(e,**{'47C':c}).items()}))
    return values

def stats(d):
    return dict(summary={k:summarize(d,k) for k in ('46','47','47C')},
                vs47=compare(d,'47C','47'),vs46=compare(d,'47C','46'))

def run():
    check()
    for line in (HERE/'estudio_corto.sha256').read_text().splitlines():
        digest,name = line.split()
        assert sha256((HERE/name).read_bytes()).hexdigest()==digest
    jobs = [(folder,i) for folder,ids in SETS for i in ids]
    assert not set(weights()['g'])&set(i for _,i in jobs)
    with ProcessPoolExecutor(6) as pool:
        rows = [q for group in pool.map(job,jobs,chunksize=5) for q in group]
    assert len(rows)==1920 and len({r['key'] for r in rows})==960
    result = {}
    for limit in ('8','10'):
        d = [q for q in rows if q['limit']==limit]
        box = {group:stats([r for r in d if r['group']==group]) for group in ('retoma','normal')}
        box['todos'] = stats(d)
        box['cruces_disponibles'] = sum(bool(r['T'] and r['T']<=int(limit)) for r in d)
        assert box['todos']['vs47']['newfp']==box['todos']['vs47']['avoided']==0
        result[limit] = box
        print(limit,box['todos'],flush=True)
    save(ROOT/'corto_resultado.json',result)
    with (OUT/'Replica.csv').open('w',encoding='utf-8-sig',newline='') as f:
        writer = csv.writer(f)
        writer.writerow(['mano','video','grupo','limite_s','t90_simulado_s','motor','t90_modelo_s',
                         'emision_desde_retirada_s','error_abs_s','falso','prematuro'])
        for r in rows:
            for k,v in r['predictions'].items():
                e = v['value']
                writer.writerow([r['seed'],r['key'],r['group'],r['limit'],r['T'],k,
                    e['t90'] if e else None,e['at']-r['start'] if e else None,v['error'],v['fp'],v['early']])

if __name__=='__main__':
    run()

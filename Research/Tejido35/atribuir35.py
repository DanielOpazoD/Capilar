"""Atribución posterior de falsas alarmas. Conservar mano, óptica, presión y ruido."""
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
import csv
import os
from pathlib import Path
import tempfile
import torch

from analizar35 import read
from laboratorio35 import ROOT,save
from simular35 import design,Moving


def replay(entry):
    torch.set_num_threads(1)
    seed=int(entry['group'])
    family=list(design(seed,entry['bank']))
    scene=Moving(family[0])
    r=next(x for x in family if x['key']==entry['key'])
    assert not r['T']
    options=dict(original={},sinMovil=dict(sweep=0.),sinFijo=dict(spot=0.),
                 sinAmbos=dict(spot=0.,sweep=0.),neutro=dict(tint=[1.,1.,1.]))
    if r['neighbor']:
        options['sinVecino']=dict(neighbor=False)
    cases={}
    with tempfile.TemporaryDirectory() as folder:
        for name,edit in options.items():
            file=scene.render(dict(r,**edit),Path(folder))
            measurement,_=read(Path(folder)/(r['key']+'.mp4'),full_window=False)
            value=measurement.get('t90_s')
            if name=='original':
                assert file['sha256']==entry['digest']
                assert value and abs(value-float(entry['final']))<.0002
            cases[name]=dict(value=value,reason=measurement.get('motivo',''))
    return dict(key=r['key'],kind=r['kind'],family=seed,results=cases)


def run():
    failed=[]
    for table in ('examen','destellos'):
        with (ROOT/(table+'.csv')).open(encoding='utf-8-sig') as f:
            failed.extend(r for r in csv.DictReader(f) if r['final'] and not float(r['T']))
    with ProcessPoolExecutor(int(os.getenv('NCPU','4'))) as pool:
        cases=list(pool.map(replay,failed))
    totals={}
    for k in sorted({name for r in cases for name in r['results']}):
        values=[r['results'][k] for r in cases if k in r['results']]
        a=[v['value'] for v in values if v['value'] is not None]
        totals[k]=dict(tested=len(values),fp=len(a),slow=sum(t>=6. for t in a),
                       reasons=dict(Counter(v['reason'] for v in values if v['reason'])))
    save(ROOT/'atribucion.json',dict(totals=totals,families=len({r['family'] for r in cases}),cases=cases))
    print(totals)


if __name__=='__main__':
    run()

"""Fijar antes del examen. El banco de calibración solo ajusta el ancho de la banda."""
import json
from banco45 import ROOT,BANK,save
from entradas45 import prior,seal
from arbol45 import digest
from politica45 import decide,SLOW
from incertidumbre41 import quantile_by_hand
from fuentes45 import TRAIN,clips

RULE = {'pass':.90,'legacy':.72,'rest_old':.09,'rest':.06,'min_change':.007,
        'lag':15.,'agreement':2.5,'scatter':2.55,'clock':3.5,'color':.30,'shift':0.,'factor':1.}


def read(name):
    return json.loads((ROOT/(name+'.json')).read_text())


def partition():
    stages = {n:{r['seed'] for _,r in clips(n)} for n in (*TRAIN,'desarrollo','calibracion','breves')}
    stages.update({n:set(s) for n,s in BANK.items()})
    assert all(stages[a].isdisjoint(stages[b]) for a in stages for b in stages if a!=b)
    return {n:len(s) for n,s in stages.items()}


def calibration(cfg):
    scores = []
    for sample in read('calibracion'):
        r = sample['r']
        e = decide(sample['original'],sample['views'],cfg)
        if e and e['branch']==SLOW and r['T'] and e['at']>=r['start']+r['T']:
            scores.append((r['seed'],abs(e['t90']-r['T'])/e['spread']))
    return dict(quantile_by_hand(scores),events=len(scores))


def run():
    out = ROOT/'regla.json'
    if out.exists():
        raise FileExistsError('Hay una regla sellada.')
    cfg = dict(RULE,previous=prior(),input=seal(),trees=digest(),hands=partition())
    cfg['calibration'] = calibration(cfg)
    cfg['factor'] = cfg['calibration']['factor']
    print(cfg['hands'],cfg['calibration'])
    save(out,cfg)


if __name__=='__main__':
    run()

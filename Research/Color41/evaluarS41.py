"""Exactamente los mismos denominadores, cortes y referencias del primer brazo."""
from collections import defaultdict
from unittest.mock import patch
import sys
import evaluar41
from observar39 import save
from salvaguarda41 import ROOT,config,timeline


def label(data,mode):
    if isinstance(data,dict):
        return {(mode if k=='41' else 'at'+mode if k=='at41' else k):label(v,mode) for k,v in data.items()}
    if isinstance(data,list):
        return [label(v,mode) for v in data]
    return data


def run(mode):
    cfg = config(mode)
    rows = defaultdict(list)
    with patch('evaluar41.timeline',timeline):
        for kind,row in evaluar41.examples(cfg):
            rows[kind].append(row)
    if mode=='41C':
        for r in rows['cuts']:
            assert r.get('41') is None or r['40C'] is not None
        for _,old,new in zip(*(iter(rows['events']),)*3,strict=True):
            if new['value']:
                assert old['value'] and old['value']['at']<=new['value']['at']
    result = label(evaluar41.results(cfg,**rows),mode)
    for e in rows['events']:
        if e['arm']=='41':
            e['arm'] = mode
    evaluar41.write('cuts'+mode[-1],label(rows['cuts'],mode))
    evaluar41.write('states'+mode[-1],rows['states'])
    save(ROOT/('cierres'+mode[-1]+'.json'),rows['events'])
    save(ROOT/('resultado'+mode[-1]+'.json'),result)
    print(mode,result['t90']['files'][mode],result['locks'][mode],flush=True)


if __name__=='__main__':
    for mode in sys.argv[1:]:
        run(mode)

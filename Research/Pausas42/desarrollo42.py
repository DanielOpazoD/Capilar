"""Ensayo exclusivamente con los 528 archivos ya conocidos de 41."""
import json
from banco42 import ROOT
from registros41 import bank,TEST
from observar39 import save
from evaluar42 import assess,compare,earlier,config


def previous():
    p = ROOT/'prev.json'
    if p.exists():
        yield from json.loads(p.read_text())
        return
    rows = []
    cfg = config('41C')
    for name in TEST:
        for r,seq,*_ in bank(name):
            event = list(earlier(seq,cfg))[-1]['event']
            rows.append((r,seq,event))
    save(p,rows)
    yield from rows


def check(reader):
    data = []
    cfg = config('41C')
    for r,seq,old in previous():
        kind = {'positivo':'normal','lento':'normal','incompleto':'parcial',
                'control':'control','reanudado':'retoma'}[r['kind']]
        rec = dict(key=r['key'],T=r['T'],hand=r['seed'],kind=kind)
        r = dict(r,type=kind,pause=r.get('pause',41.),resume=r.get('resume',42.))
        for arm,fn in [('41C',earlier),('42',reader)]:
            rec[arm],h = assess(r,seq,fn,cfg)
            if arm=='41C':
                assert old==h[-1]['event']
        if old and rec['41C']['at']!=rec['42']['at']:
            print('cambio',r['kind'],r['T'],rec['41C']['at'],rec['42']['at'],rec['41C']['hit'])
        data.append(rec)
    assert len(data)==528
    results = compare(data)['all']
    print(results['41C'],results['42'],results['lost_hits'],results['delayed'])
    return results


if __name__=='__main__':
    from politica42 import timeline
    save(ROOT/'desarrollo.json',check(timeline))

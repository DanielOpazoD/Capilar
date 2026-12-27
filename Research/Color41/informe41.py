"""Informe local de las estimaciones congeladas, sin medios ni recursos remotos."""
from pathlib import Path
from collections import defaultdict
import json
import numpy as np
from banco41 import ROOT

OUT = ROOT.parents[2]/'outputs'/'Capilar-41'
LAB = Path(__file__).resolve().parent


def read(name):
    return json.loads((ROOT/(name+'.json')).read_text())


def aggregate():
    base = read('resultado')
    s = read('resultadoS')
    c = read('resultadoC')
    arms = {'40C':base,'41':base,'41S':s,'41C':c}
    replays = {}
    for tag,k in (('','41'),('S','41S'),('C','41C')):
        rows = read('relectura'+tag)
        assert len(rows)==arms[k]['locks'][k]['issued']
        photos = [r['photo'] for r in rows if r['photo']]
        replays[k] = dict(n=len(rows),matches=sum(r['matches'] for r in rows),
            shortened=sum(r['shortened'] for r in rows),tail=sum(r['tail'] for r in rows),
            labels=len(photos),inside=sum(r['inside'] for r in photos),
            mae={v:float(np.mean([r[v] for r in photos])) for v in ('recent','model')})
    pairs = read('paresS')
    paired = {k:sum(v[k] for v in pairs) for k in pairs[0] if k not in ('seed','end')}
    causal = read('causa')
    interventions = {k:[sum(r['issue'] is not None for r in causal['variants'] if r[k]==i)
                       for i in range(3 if k=='noise' else 2)] for k in ('sweep','spot','gain','motion','noise')}
    # En los márgenes conservar a los lectores seguros. Los cierres prematuros del
    # primer brazo 41 se registran aparte y nunca se contabilizan como aciertos válidos.
    windows = {}
    safe = ('40C','41S','41C')
    for ref in ('t90','t99'):
        w = {k:arms[k][ref] for k in safe}
        cells = {'files':{k:w[k]['files'][k] for k in safe},'cuts':{k:w[k]['cuts'][k] for k in safe}}
        for tag in ('1','3','4.5'):
            cells[tag] = {k:w[k]['margins'][ref+'_'+tag][k] for k in safe}
        windows[ref] = dict(cells=cells,excluded=s[ref]['excluded'],paired=c[ref]['paired'])
    all_files = {k:dict(v['all'][k],fp=v['locks'][k]['false'],issued=v['locks'][k]['issued'])
                 for k,v in arms.items()}
    groups = {tag:{k:arms[k]['groups'][tag][k] for k in safe} for tag in s['groups']}
    # Contrastar el conteo con el primer cierre observado, sin inferirlo del CSV por corte.
    gains = {}
    for suffix in ('S','C'):
        records = read('cierres'+suffix)
        k = '41'+suffix
        seen = defaultdict(dict)
        for r in records:
            if r['T'] and not r['false'] and r['value']:
                seen[r['key']][r['arm']] = abs(r['value']['t90']-r['T'])
        both = [v for v in seen.values() if k in v and '40C' in v]
        added = [v[k] for v in seen.values() if k in v and '40C' not in v]
        lost = [v['40C'] for v in seen.values() if k not in v and '40C' in v]
        gains[k] = dict(common=len(both),added=len(added),lost=len(lost),
                        plus_hits=sum(e<.5 for e in added),minus_hits=sum(e<.5 for e in lost),
                        shared_hits=[sum(r[arm]<.5 for r in both) for arm in ('40C',k)])
    return dict(all=all_files,windows=windows,groups=groups,photos=s['color'],bands=c['bands'],
                common=c['common'],gain=gains,pairs=paired,checks=replays,interventions=interventions,
                example=causal['story'],pause=causal['since'],floor=causal['floor'],states=s['states'])


if __name__=='__main__':
    from observar39 import save
    data = aggregate()
    save(ROOT/'informe.json',data)
    OUT.mkdir(parents=True,exist_ok=True)
    template = (LAB/'informe41.html').read_text()
    assert template.count('__RESULTADOS__')==1
    raw = json.dumps(data,ensure_ascii=False,separators=(',',':'),allow_nan=False)
    (OUT/'Capilar41.html').write_text(template.replace('__RESULTADOS__',raw))
    print(data['interventions'],data['gain'],data['checks']['41S'])

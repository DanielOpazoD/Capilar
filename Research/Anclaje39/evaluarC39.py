"""Comparación de la última prueba con las mismas ventanas y definiciones de 39 y 39B."""
from collections import Counter
import csv
import json
from bancoC39 import ROOT,SETS,frames
from observar39 import save
from politicaC39 import first
import evaluarB39


def generate(name):
    for r in frames(name):
        obs = json.loads((ROOT/name/'lecturas'/(r['key']+'.json')).read_text())
        seq = obs['history']
        event = first(seq)
        spec = dict(bank=name,key=r['key'],group=r['seed'],kind=r['kind'],T=r['T'] or 0.,
                    rest=r['rest'] or 0.,start=r['start'],glove=r['glove'],fingers=r['n'],
                    intense=r['intense'],neighbor=r['neighbor'])
        for label,c in obs['cuts'].items():
            row = dict(spec,label=label,flag='límite',stop=None)
            if c is not None:
                stop = c['stop']
                flag = r['kind'] if not r['T'] else 'antes' if stop+1.e-7<r['start']+r['T'] else 'observable'
                row.update(stop=stop,flag=flag)
                for key in ('38','38c','start38'):
                    row[key] = c.get(key)
                v = first(o for o in seq if o['meta']['tick']<=stop+1.e-7)
                assert v==(event if event and event['at']<=stop+1.e-7 else None)
                row['39C'] = v['t90'] if v else None
                if v:
                    row.update(start39C=v['onset'],instant39C=v['instant'],at39C=v['at'],
                               radius=v['interval'],branch=v['branch'])
                    assert v['instant']<=v['at']<=stop+1.e-7
            yield row
        yield dict(spec,flag='final',label='39C',value=event)


def compare(rows,events):
    # Los nombres de las columnas se adaptan exclusivamente para las métricas.
    def previous(r):
        return dict(r,bank=SETS[r['bank']][0],label='39B' if r['label']=='39C' else r['label'],
                    **{'39B':r.get('39C')})
    data = evaluarB39.compare(list(map(previous,rows)),list(map(previous,events)))
    out = json.loads(json.dumps(data,allow_nan=False).replace('"39B":','"39C":'))
    out['branches'] = dict(Counter(r['value']['branch'] for r in events if r['value']))
    return out


if __name__=='__main__':
    items = [r for bank in SETS for r in generate(bank)]
    events = [r for r in items if r['flag']=='final']
    rows = [r for r in items if r['flag']!='final']
    assert len(rows)==240*10+400*17 and len(events)==640
    assert len({(r['key'],r['label']) for r in rows})==len(rows)
    save(ROOT/'ultima.json',compare(rows,events))
    save(ROOT/'cierresC.json',events)
    with (ROOT/'ultima.csv').open('w',encoding='utf-8-sig',newline='') as f:
        fields = list(dict.fromkeys(k for r in rows for k in r))
        writer = csv.DictWriter(f,fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)

"""Una segunda prueba con otras semillas. La métrica y los cortes son los del examen inicial."""
from collections import Counter
import csv
import json
from banco39 import ROOT
from observar39 import save
from replica39 import frames
from politicaB39 import first
import evaluar39 as metrics


def generate(name):
    for r in frames(name):
        k = r['key']+'.json'
        cache = ROOT/name
        ref = json.loads((cache/'scores'/k).read_text())
        history = json.loads((cache/'escalas'/k).read_text())
        event = first(history)
        spec = dict(bank=name,key=r['key'],group=r['seed'],kind=r['kind'],T=r['T'] or 0.,
                    rest=r['rest'] or 0.,start=r['start'],glove=r['glove'],fingers=r['n'],
                    intense=r['intense'],neighbor=r['neighbor'])
        for label,c in ref['cuts'].items():
            row = dict(spec,label=label,flag='límite',stop=None)
            if c is not None:
                stop = c['stop']
                flag = r['kind'] if not r['T'] else 'antes' if stop+1.e-7<r['start']+r['T'] else 'observable'
                row.update(stop=stop,flag=flag)
                for key in ('38','38c','start38'):
                    row[key] = c.get(key)
                v = first(o for o in history if o['meta']['tick']<=stop+1.e-7)
                assert v==(event if event and event['at']<=stop+1.e-7 else None)
                row['39B'] = v['t90'] if v else None
                if v:
                    row.update(start39B=v['onset'],instant39B=v['instant'],at39B=v['at'],radius=v['interval'])
                    assert v['instant']<=v['at']<=stop+1.e-7
            yield row
        yield dict(spec,flag='final',label='39B',value=event)


def translate(obj):
    if isinstance(obj,list):
        return [translate(v) for v in obj]
    if isinstance(obj,dict):
        return {('39B' if k=='39' else k):translate(v) for k,v in obj.items() if k!='39s'}
    return obj


def compare(rows,events):
    # Adaptador local para aplicar sin modificaciones las mismas métricas y el mismo remuestreo.
    def as_trial(r):
        return dict(r,bank={'replica':'prueba','estres':'borde'}[r['bank']],
                    **{'39':r.get('39B'),'39s':None})
    data = list(map(as_trial,rows))
    early = [r for r in data if r['bank']=='prueba' and 0<r['T']<=10.
             and r['label'].startswith(('t90_','t99_')) and r['flag']=='observable']
    return translate(dict(total=dict(cuts=len(rows),files=len({r['key'] for r in rows}),
                                     hands=len({r['group'] for r in rows})),
                     flags=dict(Counter(r['flag'] for r in rows)),
                     t90=metrics.window(data,'t90'),t99=metrics.window(data,'t99'),
                     short=metrics.table([r for r in early if r['T']<=8.]),
                     middle=metrics.table([r for r in early if r['T']>8.]),
                     safety=metrics.safety(data),stability=metrics.stability(data),
                     audit={'39B':metrics.audit(list(map(as_trial,events)),'39B')}))


def run():
    data = list(generate('replica'))+list(generate('estres'))
    final = [r for r in data if r['flag']=='final']
    rows = [r for r in data if r['flag']!='final']
    assert len(rows)==240*10+340*17 and len(final)==580
    assert len({(r['key'],r['label']) for r in rows})==len(rows)
    out = compare(rows,final)
    save(ROOT/'replica.json',out)
    save(ROOT/'cierresB.json',final)
    with (ROOT/'replica.csv').open('w',encoding='utf-8-sig',newline='') as f:
        fields = list(dict.fromkeys(k for r in rows for k in r))
        writer = csv.DictWriter(f,fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)


if __name__=='__main__':
    run()

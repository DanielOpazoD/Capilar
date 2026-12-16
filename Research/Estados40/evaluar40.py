"""Prueba posterior al cierre del modelo. La verdad simulada jamás se entrega al lector."""
from collections import Counter,defaultdict
import csv
import json
import numpy as np
from banco40 import ROOT,frames,TEST,curve
from prefijos39 import TICKS
from observar39 import save
from politicaC39 import first as previous
from politica40 import policy,timeline
from representacion40 import state,LABELS
from metricas40 import ARMS,WINDOWS,window,confusion,negatives,table


def write(name,rows):
    with (ROOT/(name+'.csv')).open('w',newline='') as f:
        w = csv.DictWriter(f,list(dict.fromkeys(k for r in rows for k in r)))
        w.writeheader()
        w.writerows(rows)


def examples():
    cfg = policy()
    for bank in TEST:
        base = ROOT/bank
        assert json.loads((base/'red.json').read_text())==cfg['hashes']
        for r in frames(bank):
            spec = dict(bank=bank,key=r['key'],group=r['seed'],kind=r['kind'],T=r['T'] or 0.,
                        rest=r['rest'] or 0.,start=r['start'],glove=r['glove'],fingers=r['n'],
                        intense=r['intense'],neighbor=r['neighbor'])
            with np.load(base/'vistas'/(r['key']+'.npz'),allow_pickle=False) as z:
                history,cuts = (json.loads(str(z[k])) for k in ('history','cuts'))
            series = json.loads((base/'modelo'/(r['key']+'.json')).read_text())
            result = list(timeline(series,cfg))
            assert [x['at'] for x in result]==list(TICKS)
            locked = result[-1]['event']
            prior = previous(history)
            issued = {'39C':prior,'40':locked}
            for v in result:
                tick = v['at']
                assert v['event']==(locked if locked and locked['at']<=tick else None)
                elapsed = tick-r['start']
                d = float(curve(elapsed,r))
                label = state(d,float(curve(elapsed-2.,r)),elapsed,r['kind']=='control')
                yield 'state',dict(spec,tick=tick,truth=label,state=v['state'],real=LABELS[label],
                              estimated=LABELS[v['state']],reason=v['reason'],observed=v['observed'],
                              deficit=d,t90=v['event']['t90'] if v['event'] else None)
            for label,c in cuts.items():
                out = dict(spec,label=label,flag='límite',stop=None)
                if c is not None:
                    end = c['stop']
                    flag = (r['kind'] if not r['T'] else 'antes' if end+1.e-7<r['start']+r['T'] else 'observable')
                    out.update(stop=end,flag=flag)
                    for k in ('38','38c','start38'):
                        out[k] = c.get(k)
                    for k,event in issued.items():
                        v = event if event and event['at']<=end+1.e-7 else None
                        out[k] = v['t90'] if v else None
                        if v:
                            out['at'+k] = v['at']
                            assert v['instant']<=v['at']<=end+1.e-7
                    prefix = [v for v in result if v['at']<=end+1.e-7]
                    out['state'] = LABELS[prefix[-1]['state'] if prefix else 4]
                yield 'cut',out
            for k,v in issued.items():
                bad = bool(v and (not r['T'] or v['at']<r['start']+r['T']-1.e-7))
                yield 'lock',dict(spec,arm=k,value=v,false=bad)


def summarize(rows,visits,events):
    assert len(visits)==704*17 and len(events)==704*2
    out = {ref:window(rows,ref) for ref in WINDOWS}
    out['negatives'] = negatives(rows)
    out['states'] = {k:confusion(a) for k,a in [
        ('all',visits),('visible',[v for v in visits if v['observed']]),
        *[(s,[v for v in visits if v['bank']==s]) for s in TEST]]}
    out['reasons'] = dict(Counter(x['reason'] for x in visits))
    out['unlocked'] = dict(Counter(x['reason'] for x in visits if x['truth']==1 and x['t90'] is None))
    out['locks'] = {}
    for k in ('39C','40'):
        items = [r for r in events if r['arm']==k and r['value']]
        early = [r for r in items if r['false']]
        eligible = [r for r in items if r['T'] and not r['false']]
        wait = [r['value']['at']-r['start']-r['T'] for r in eligible]
        err = [abs(r['value']['t90']-r['T']) for r in eligible]
        out['locks'][k] = dict(issued=len(items),early=len(early),false_keys=[r['key'] for r in early],
                          hit=sum(e<.50 for e in err),eligible=len(err),ge1=sum(e>=1 for e in err),
                          mae=float(np.mean(err)) if err else None,
                          wait=np.quantile(wait,[.1,.5,.9]).tolist() if wait else None,
                          within=sum(e<=r['value']['interval'] for e,r in zip(err,eligible)),
                          hands=len({r['group'] for r in items}))
    out['short'] = {str(s):table([r for r in rows if r['label'] in WINDOWS['t90'] and
                  r['flag']=='observable' and s<r['T']<=(8 if s==0 else 10)]) for s in [0,8]}
    out['fixed'] = {k:table([r for r in rows if r['flag']=='observable' and r['label']==k and r['T']>10])
                    for k in ('f20','f27','f35')}
    out['challenge'] = {k:table([r for r in rows if r['kind']==k and r['flag']=='observable'])
                        for k in ('lento','reanudado')}
    return out


if __name__=='__main__':
    lists = defaultdict(list)
    for name,row in examples():
        lists[name].append(row)
    summary = summarize(lists['cut'],lists['state'],lists['lock'])
    write('cortes',lists['cut'])
    write('estados',lists['state'])
    save(ROOT/'cierres.json',lists['lock'])
    save(ROOT/'resultado.json',summary)
    for ref in WINDOWS:
        print(ref,summary[ref]['cuts'])
    print(summary['locks'],summary['negatives'],summary['states']['all'])

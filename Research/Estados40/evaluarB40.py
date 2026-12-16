"""Réplica de 40B. Repetir en las mismas 144 manos los tres lectores congelados."""
from collections import defaultdict,Counter
import json
import numpy as np
from banco40 import ROOT,curve
from replica40 import GROUPS,scenes
from observar39 import save
from evaluar40 import write
from metricas40 import table,paired,confusion,WINDOWS
from politicaC39 import first as previous
from politica40 import policy,timeline,LABELS
from politicaB40 import config,timeline_b
from representacion40 import state
from prefijos39 import TICKS

ARMS = ('38c','39C','40','40B')


def examples():
    cfg,new = policy(),config()
    for bank in GROUPS:
        base = ROOT/bank
        assert json.loads((base/'red.json').read_text())==new['hashes']
        for r in scenes(bank):
            spec = dict(bank=bank,key=r['key'],group=r['seed'],kind=r['kind'],T=r['T'] or 0.,
                        rest=r['rest'] or 0.,start=r['start'],glove=r['glove'],fingers=r['n'],
                        intense=r['intense'],neighbor=r['neighbor'])
            with np.load(base/'vistas'/(r['key']+'.npz'),allow_pickle=False) as z:
                history,cuts = (json.loads(str(z[k])) for k in ('history','cuts'))
            seq = json.loads((base/'modelo'/(r['key']+'.json')).read_text())
            before = list(timeline(seq,cfg))
            result = list(timeline_b(zip(seq,history,strict=True),new))
            issued = {'39C':previous(history),'40':before[-1]['event'],'40B':result[-1]['event']}
            locked = issued['40B']
            by_tick = {v['at']:v for v in before}
            for v in result:
                tick = v['at']
                assert v['event']==(locked if locked and locked['at']<=tick else None)
                elapsed = tick-r['start']
                d = float(curve(elapsed,r))
                label = state(d,float(curve(elapsed-2.,r)),elapsed,r['kind']=='control')
                yield 'state',dict(spec,tick=tick,truth=label,state=v['state'],real=LABELS[label],
                              state40=by_tick[tick]['state'] if tick in TICKS else None,
                              estimated=LABELS[v['state']],reason=v['reason'],observed=v['observed'],
                              deficit=d,t90=v['event']['t90'] if v['event'] else None)
            for label,c in cuts.items():
                out = dict(spec,label=label,flag='límite',stop=None)
                if c is not None:
                    end = c['stop']
                    flag = (r['kind'] if not r['T'] else 'antes' if end+1.e-7<r['start']+r['T'] else 'observable')
                    out.update(stop=end,flag=flag)
                    out['38c'] = c.get('38c')
                    for k,event in issued.items():
                        v = event if event and event['at']<=end+1.e-7 else None
                        out[k] = v['t90'] if v else None
                        if v:
                            out['at'+k] = v['at']
                            assert v['instant']<=v['at']<=end+1.e-7
                    states = [v['state'] for v in result if v['at']<=end+1.e-7]
                    out['state'] = LABELS[states[-1] if states else 4]
                yield 'cut',out
            for k,v in issued.items():
                bad = bool(v and (not r['T'] or v['at']<r['start']+r['T']-1.e-7))
                yield 'lock',dict(spec,arm=k,value=v,false=bad)


def rates(rows):
    return table(rows,ARMS)


def compare(rows,k):
    # Emparejar con el programa existente, que reserva la columna 40 al candidato.
    q = [dict(r,ref=r[k],**{'40':r['40B']}) for r in rows]
    data = paired(q,'ref')
    d = data['common']
    data['common'] = {k:d['ref'],'40B':d['40']}
    return data


def window(rows,ref):
    targets = [r for r in rows if r['bank']=='replica' and r['T']>10. and r['label'] in WINDOWS[ref]]
    usable = [r for r in targets if r['flag']=='observable']
    assert len(targets)==288
    by_file = defaultdict(list)
    for r in usable:
        by_file[r['key']].append(r)
    first = []
    for group in by_file.values():
        seq = sorted(group,key=lambda r:r['stop'])
        first.append(dict(seq[0],**{k:next((r[k] for r in seq if r[k] is not None),None) for k in ARMS}))
    return dict(planned=len(targets),excluded=len(targets)-len(usable),cuts=rates(usable),files=rates(first),
                paired={k:compare(usable,k) for k in ARMS[:-1]},
                paired_files={k:compare(first,k) for k in ARMS[:-1]},
                margins={v:rates([r for r in usable if r['label']==v]) for v in WINDOWS[ref]},
                times={str(s):rates([r for r in usable if s<r['T']<=s+2]) for s in (10,12,14,16)},
                conditions={s:rates([r for r in usable if cond(r)]) for s,cond in {
                    'guante':lambda r:bool(r['glove']),'sin_guante':lambda r:not r['glove'],
                    'varios':lambda r:r['fingers']>1,'vecino':lambda r:r['neighbor'],
                    'reflejo':lambda r:r['intense']}.items()})


def summarize(rows,all_visits,events):
    visits = [v for v in all_visits if v['tick'] in TICKS]
    assert len(visits)==368*17 and len(events)==368*3
    out = {ref:window(rows,ref) for ref in WINDOWS}
    out['negatives'] = {}
    for s in ('antes','control','incompleto'):
        a = [r for r in rows if r['flag']==s]
        results = {}
        for k in ARMS:
            errors = [r for r in a if r[k] is not None]
            results[k] = dict(issued=len(errors),cuts=len(a),files=len({x['key'] for x in a}),
                            bad_files=len({x['key'] for x in errors}),bad_hands=len({x['group'] for x in errors}))
        out['negatives'][s] = results
    out['states'] = {k:confusion(a) for k,a in [
        ('all',visits),('visible',[v for v in visits if v['observed']]),('every',all_visits),
        ('40',[dict(v,state=v['state40']) for v in visits]),
        *[(s,[v for v in visits if v['bank']==s]) for s in GROUPS]]}
    out['unlocked'] = dict(Counter(x['reason'] for x in visits if x['truth']==1 and x['t90'] is None))
    out['locks'] = {}
    for k in ARMS[1:]:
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
    out['short'] = {str(s):rates([r for r in rows if r['label'] in WINDOWS['t90'] and
                  r['flag']=='observable' and s<r['T']<=(8 if s==0 else 10)]) for s in [0,8]}
    out['challenge'] = {k:rates([r for r in rows if r['kind']==k and r['flag']=='observable'])
                        for k in ('lento','reanudado')}
    return out


if __name__=='__main__':
    lists = defaultdict(list)
    for name,row in examples():
        lists[name].append(row)
    summary = summarize(lists['cut'],lists['state'],lists['lock'])
    write('cortesB',lists['cut'])
    write('estadosB',lists['state'])
    save(ROOT/'cierresB.json',lists['lock'])
    save(ROOT/'resultadoB.json',summary)
    print(summary['locks'],summary['negatives'],summary['states']['all'])

"""Examen independiente. Las etiquetas y los márgenes se unen sólo tras cerrar la decisión."""
from collections import Counter,defaultdict
import csv
import json
import numpy as np
from observar39 import save
from banco41 import curve,ROOT
from registros41 import bank,TEST
from politica41 import timeline,config,aligned,diagnose,UNKNOWN,DONE
from metricas40 import WINDOWS,table,paired,confusion
from representacion40 import state
from prefijos39 import TICKS
from incertidumbre41 import optical_rows,by_window

ARMS = ('39C','40C','41')


def write(name,rows):
    with (ROOT/(name+'.csv')).open('w',newline='') as f:
        keys = dict.fromkeys(k for r in rows for k in r)
        out = csv.DictWriter(f,fieldnames=keys)
        out.writeheader()
        out.writerows(rows)


def examples(cfg):
    for name in TEST:
        data = list(bank(name,details=True))
        for r,seq,prior,cuts in data:
            spec = dict(bank=name,key=r['key'],group=r['seed'],kind=r['kind'],T=r['T'] or 0.,
                        rest=r['rest'] or 0.,start=r['start'],glove=r['glove'],fingers=r['n'],
                        intense=r['intense'],neighbor=r['neighbor'],alternate=r['alternate'])
            visits = list(timeline(seq,cfg))
            old = next((x['baseline'] for x in seq if x.get('baseline')),None)
            new = visits[-1]['event']
            events = dict(zip(ARMS,(prior,old,new)))
            # Recorrer la misma agenda en ambos lectores, conservando el estado ya confirmado.
            prev = None
            for j,x in enumerate(seq):
                tick = x['m']['tick']
                u = tick-r['start']
                truth = state(float(curve(u,r)),float(curve(u-2.,r)),u,r['kind']=='control')
                z = visits[min(j,len(visits)-1)]
                assert z['at']==tick or z['event'] and z['at']<tick
                z0 = DONE if old and old['at']<=tick else diagnose(x,prev) if aligned(prev,x) else UNKNOWN
                yield 'states',dict(spec,tick=tick,truth=truth,state=z['state'],old=z0,
                       reading=z['at']==tick,reason=z['reason'],issued=bool(z['event']))
                if 'net' in x:
                    prev = x
            for k,v in events.items():
                bad = bool(v and (not r['T'] or v['at']<r['start']+r['T']-1.e-7))
                yield 'events',dict(spec,arm=k,value=v,false=bad)
            for label,cut in cuts.items():
                out = dict(spec,label=label,flag='límite',stop=None)
                if cut:
                    stop = cut['stop']
                    flag = r['kind'] if not r['T'] else 'antes' if stop<r['start']+r['T']-1.e-7 else 'observable'
                    out.update(stop=stop,flag=flag)
                    for k,e in events.items():
                        issued = e and e['at']<=stop+1.e-7
                        out[k] = e['t90'] if issued else None
                        if issued:
                            assert e['instant']<=e['at']<=stop+1.e-7
                            out['at'+k] = e['at']
                            if k=='41':
                                out['radius'] = e['interval']
                yield 'cuts',out
        if name!='pausa':
            yield from (('photos',row) for row in optical_rows(name,data))


def compare(rows,other='40C'):
    a = paired([dict(r,**{'40':r['41']}) for r in rows],other)
    a['common']['41'] = a['common'].pop('40')
    return a


def window(rows,ref):
    targets = [r for r in rows if r['bank']=='nuevo' and r['T']>10. and r['label'] in WINDOWS[ref]]
    usable = [r for r in targets if r['flag']=='observable']
    assert len(targets)==432
    seen = defaultdict(list)
    for r in usable:
        seen[r['key']].append(r)
    # Una vez emitidas, las cifras no cambian. El último corte disponible incluye justo la primera.
    files = []
    for seq in seen.values():
        last = max(seq,key=lambda r:r['stop'])
        for k in ARMS:
            assert all(r[k] is None or r[k]==last[k] for r in seq)
        files.append(last)
    conditions = dict(usual=lambda r:not r['alternate'],alternative=lambda r:r['alternate'],
                      glove=lambda r:bool(r['glove']),bare=lambda r:not r['glove'],
                      several=lambda r:r['fingers']>1,neighbor=lambda r:r['neighbor'],glare=lambda r:r['intense'])
    return dict(planned=len(targets),excluded=len(targets)-len(usable),cuts=table(usable,ARMS),
                files=table(files,ARMS),paired=compare(files),paired_cuts=compare(usable),
                margins={k:table([r for r in usable if r['label']==k],ARMS) for k in WINDOWS[ref]},
                times={str(s):table([r for r in files if s<r['T']<=s+2],ARMS) for s in (10,12,14,16)},
                conditions={s:table([r for r in files if pred(r)],ARMS) for s,pred in conditions.items()})


def negatives(rows):
    out = {}
    for flag in ('control','incompleto','antes'):
        a = [r for r in rows if r['flag']==flag]
        out[flag] = {}
        for k in ARMS:
            bad = [r for r in a if r[k] is not None]
            out[flag][k] = dict(issued=len(bad),cuts=len(a),files=len({r['key'] for r in a}),
                                bad_files=len({r['key'] for r in bad}))
    return out


def bands(events):
    valid = [r for r in events if r['arm']=='41' and r['value'] and not r['false']]
    def summary(rows):
        widths = [r['value']['interval'] for r in rows]
        groups = defaultdict(list)
        for r in rows:
            groups[r['group']].append(abs(r['value']['t90']-r['T'])<=r['value']['interval'])
        return dict(n=len(rows),within=sum(sum(g) for g in groups.values()),hands=len(groups),
                    all_covered=sum(all(g) for g in groups.values()),
                    median_radius=float(np.median(widths)) if widths else None)
    return dict(all=summary(valid),short=summary([r for r in valid if r['T']<=10.]),
                primary=summary([r for r in valid if r['bank']=='nuevo' and r['T']>10.
                    and r['value']['at']-r['start']-r['T']<=4.5+1.e-7]))


def results(cfg,cuts,events,states,photos):
    assert len(events)==528*len(ARMS)
    out = {ref:window(cuts,ref) for ref in WINDOWS}
    out.update(negatives=negatives(cuts),bands=bands(events),
               color=by_window(photos,cfg['optical']['factor']),locks={})
    merged = {}
    for k in ARMS:
        a = [r for r in events if r['arm']==k]
        issued = [r for r in a if r['value']]
        bad = [r for r in a if r['false']]
        for r in a:
            if r['T']:
                item = merged.setdefault(r['key'],dict(r))
                item[k] = r['value']['t90'] if r['value'] and not r['false'] else None
        out['locks'][k] = dict(n=len(a),issued=len(issued),false=len(bad),
                premature=sum(bool(r['T']) for r in bad),invalid=sum(not r['T'] for r in bad),
                hands=len({r['group'] for r in bad}),routes=dict(Counter(r['value']['branch'] for r in issued)))
    files = list(merged.values())
    assert len(files)==280
    out.update(all=table(files,ARMS),common=compare(files))
    out['groups'] = {k:table([r for r in files if pred(r)],ARMS) for k,pred in dict(
        short=lambda r:r['kind']=='positivo' and r['T']<=10.,primary=lambda r:r['kind']=='positivo' and r['T']>10.,
        slow=lambda r:r['kind']=='lento',resumed=lambda r:r['kind']=='reanudado').items()}
    ticks = [v for v in states if v['tick'] in TICKS]
    assert len(ticks)==528*17
    out['states'] = {k:confusion([dict(v,state=v[field]) for v in ticks]) for k,field in
                     [('40C','old'),('41','state')]}
    out['unlocked'] = dict(Counter(x['reason'] for x in ticks if x['truth']==DONE and not x['issued']))
    return out


if __name__=='__main__':
    cfg = config()
    rows = defaultdict(list)
    for kind,row in examples(cfg):
        rows[kind].append(row)
    result = results(cfg,**rows)
    for name in ('cuts','photos','states'):
        write(name,rows[name])
    save(ROOT/'cierres.json',rows['events'])
    save(ROOT/'resultado.json',result)
    print(result['t90']['files'],result['locks'],result['bands'])

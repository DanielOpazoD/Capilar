"""Comparación pareada por mano. Siempre se incluye el denominador de abstenciones."""
import csv
from collections import defaultdict,Counter
import json
import numpy as np
from banco39 import ROOT,frames,MARGINS
from politica39 import policy,first,histories
from observar39 import save
from evaluar38 import stats

ARMS = ('38','38c','39','39s')
WINDOWS = {k:tuple(f'{k}_{v:g}' for v in MARGINS) for k in ('t90','t99')}


def documents(bank):
    for r in frames(bank):
        name = r['key']+'.json'
        base = ROOT/bank
        record = json.loads((base/'comparador'/name).read_text())
        extra = json.loads((base/'pares'/name).read_text())
        yield r,record,extra


def generate(bank):
    policy_set = policy()
    docs = list(documents(bank))
    tracks = histories([x['history'] for _,x,_ in docs],[e for _,_,e in docs])
    for (r,obs,extra),seq in zip(docs,tracks,strict=True):
        event = first(seq,policy_set['main'])
        strict = first(seq,policy_set['strict'])
        spec = dict(bank=bank,key=r['key'],group=r['seed'],kind=r['kind'],T=r['T'] or 0.,
                    rest=r['rest'] or 0.,start=r['start'],glove=r['glove'],fingers=r['n'],
                    intense=r['intense'],neighbor=r['neighbor'])
        # Recalcular la primera decisión en cada prefijo, sin transferirle la salida final.
        for label,c in obs['cuts'].items():
            out = dict(spec,label=label,flag='límite',stop=None)
            if c is not None:
                stop = c['stop']
                flag = (r['kind'] if not r['T'] else 'antes' if stop+1.e-7<r['start']+r['T'] else 'observable')
                out.update(stop=stop,flag=flag)
                for k in ('38','38c','start38'):
                    out[k] = c.get(k)
                for k,m,frozen in [('39','main',event),('39s','strict',strict)]:
                    v = first((p for p in seq if p['tick']<=stop+1.e-7),policy_set[m])
                    assert v==(frozen if frozen and frozen['at']<=stop+1.e-7 else None)
                    out[k] = v['t90'] if v else None
                    if v:
                        out['at'+k] = v['at']
                        if k=='39':
                            out.update(start39=v['onset'],instant39=v['instant'],radius=v['interval'])
                            assert v['instant']<=v['at']<=stop+1.e-7
            yield out
        for k,ev in [('39',event),('39s',strict)]:
            yield dict(spec,flag='final',label=k,value=ev,visits=len(obs['history'])+len(extra))


def table(rows,arms=ARMS):
    return {k:stats(rows,k) for k in arms}


def paired(rows):
    groups = {g:i for i,g in enumerate(sorted({r['group'] for r in rows}))}
    units = np.zeros((len(groups),9))
    common = []
    for r in rows:
        x = units[groups[r['group']]]
        x[0] += 1.
        for i,k in enumerate(('38c','39')):
            if r[k] is not None:
                x[1+i] += 1.
                x[3+i] += abs(r[k]-r['T'])<.50
                x[5+i] += abs(r[k]-r['T'])
        if r['38c'] is not None and r['39'] is not None:
            common.append(r)
            x[7] += 1.
            x[8] += abs(r['39']-r['T'])-abs(r['38c']-r['T'])
    rng = np.random.default_rng(391095)
    samples = rng.integers(0,len(groups),size=(5000,len(groups)))
    n,b,a,bh,ah,be,ae,c,ce = np.vstack([units.sum(0),units[samples].sum(1)]).T
    def ci(z):
        finite = z[1:][np.isfinite(z[1:])]
        if not len(finite):
            return None
        return dict(d=float(z[0]),ci=np.quantile(finite,[.025,.975]).tolist(),draws=len(finite))
    with np.errstate(divide='ignore',invalid='ignore'):
        return dict(hands=len(groups),common=table(common,('38c','39')),
                    coverage_pp=ci((a-b)*100/n),hits_pp=ci((ah-bh)*100/n),
                    conditional_mae=ci(ae/a-be/b),shared_mae=ci(ce/c))


def window(rows,ref):
    targets = [r for r in rows if r['bank']=='prueba' and r['T']>10. and r['label'] in WINDOWS[ref]]
    visible = [r for r in targets if r['flag']=='observable']
    groups = {'10a12':lambda r:r['T']<=12,'12a14':lambda r:12<r['T']<=14,
              '14a16':lambda r:14<r['T']<=16,'16a18':lambda r:r['T']>16,
              'guante':lambda r:r['glove'],'sinGuante':lambda r:not r['glove'],
              'tres':lambda r:r['fingers']==3,'vecino':lambda r:r['neighbor'],'intenso':lambda r:r['intense']}
    return dict(absent=len(targets)-len(visible),pooled=table(visible),paired=paired(visible),
                windows={k:table([r for r in visible if r['label']==k]) for k in WINDOWS[ref]},
                groups={k:table([r for r in visible if fn(r)]) for k,fn in groups.items()})


def safety(rows):
    def count(data):
        return dict(cuts=len(data),files=len({v['key'] for v in data}),hands=len({v['group'] for v in data}))
    def summarize(data):
        return dict(tested=count(data),**{k:count([v for v in data if v[k] is not None]) for k in ARMS})
    negatives = [r for r in rows if r['flag'] in ('antes','control','incompleto')]
    return dict(all=summarize(negatives),
                **{f:summarize([r for r in negatives if r['flag']==f]) for f in ('antes','control','incompleto')},
                events=[dict(key=r['key'],group=r['group'],flag=r['flag'],label=r['label'],
                             T=r['T'],stop=r['stop'],**{k:r[k] for k in ARMS})
                        for r in negatives if any(r[k] is not None for k in ARMS)])


def distribution(a):
    if not a:
        return dict(n=0)
    return dict(n=len(a),median=float(np.median(a)),p90=float(np.quantile(a,.90)),
                p95=float(np.quantile(a,.95)),max=float(max(a)),over50=int(sum(x>=.5 for x in a)))


def stability(rows):
    by_key = defaultdict(dict)
    for r in rows:
        if r['bank']=='prueba' and r['T']>10. and r['flag']=='observable':
            by_key[r['key']][r['label']] = r
    result = {}
    for start,end in [('t90_1','t90_4.5'),('t90_3','t90_4.5'),('t99_1','t99_4.5'),
                      ('t90_1','t99_4.5'),('f20','f35'),('f27','f35')]:
        valid = [(x[start],x[end]) for x in by_key.values() if start in x and end in x]
        stats = {}
        for k in ARMS:
            previous = [(x,y) for x,y in valid if x[k] is not None]
            drift = [abs(x[k]-y[k]) for x,y in previous if y[k] is not None]
            stats[k] = dict(eligible=len(valid),issued=len(previous),lost=len(previous)-len(drift),
                            kept=sum(v==0. for v in drift),**distribution(drift))
        common = [(x,y) for x,y in valid if all(r[k] is not None for r in (x,y) for k in ('38c','39'))]
        stats['common'] = {k:distribution([abs(x[k]-y[k]) for x,y in common]) for k in ('38c','39')}
        result[start+'-'+end] = stats
    return result


def audit(records,k):
    data = [r for r in records if r['label']==k]
    events = [r for r in data if r['value']]
    errors = [r for r in events if not r['T'] or r['value']['at']+1.e-7<r['T']+r['start']]
    slow = [r for r in data if r['bank']=='prueba' and r['T']>10.]
    valid = [r for r in slow if r['value'] and r not in errors]
    delay = [r['value']['at']-r['T']-r['start'] for r in valid]
    return dict(total=len(data),issued=len(events),premature=len(errors),
                cases=[dict(key=r['key'],group=r['group'],T=r['T'],start=r['start'],
                            kind=r['kind'],**r['value']) for r in errors],
                long=len(slow),delay=distribution(delay),by_time={str(v):sum(s<=v for s in delay)
                      for v in (1.,3.,4.5,5.,10.)},onset=distribution([abs(r['value']['onset']-r['start']) for r in valid]),
                interval=distribution([r['value']['interval'] for r in valid]),
                contains=sum(abs(r['value']['t90']-r['T'])<=r['value']['interval'] for r in valid))


def run():
    records = list(generate('prueba'))+list(generate('borde'))
    final = [r for r in records if r['flag']=='final']
    rows = [r for r in records if r['flag']!='final']
    assert len(rows)==360*10+600*17 and len(final)==960*2
    assert len({(r['key'],r['label'])for r in rows})==len(rows)
    earlier = [r for r in rows if r['bank']=='prueba' and 0<r['T']<=10.
               and r['label'].startswith(('t90_','t99_')) and r['flag']=='observable']
    out = dict(total=dict(cuts=len(rows),files=len({r['key']for r in rows}),hands=len({r['group']for r in rows})),
               flags=dict(Counter(r['flag'] for r in rows)),t90=window(rows,'t90'),t99=window(rows,'t99'),
               short=table([r for r in earlier if r['T']<=8.]),middle=table([r for r in earlier if r['T']>8.]),
               safety=safety(rows),stability=stability(rows),audit={k:audit(final,k) for k in ('39','39s')})
    save(ROOT/'resultado.json',out)
    save(ROOT/'cierres.json',final)
    with (ROOT/'resultado.csv').open('w',encoding='utf-8-sig',newline='') as f:
        fields = list(dict.fromkeys(k for r in rows for k in r))
        write = csv.DictWriter(f,fieldnames=fields)
        write.writeheader()
        write.writerows(rows)


if __name__=='__main__':
    run()

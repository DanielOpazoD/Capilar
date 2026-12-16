"""Resultado retrospectivo de 40C. No mezclar estas dos series con las nuevas."""
from collections import Counter,defaultdict
import json
import numpy as np
from contraste40 import load,source,proposals,BANKS,ROOT
from politicaC40 import candidate,config
from politicaC39 import first as prior
from evaluar40 import write
from metricas40 import WINDOWS,table,paired
from observar39 import save

ARMS = ('38c','39C','40C')


def examples(names):
    cfg = config()
    for bank in names:
        for r in source(bank):
            spec = dict(bank=bank,key=r['key'],group=r['seed'],kind=r['kind'],T=r['T'] or 0.,
                        rest=r['rest'] or 0.,start=r['start'],glove=r['glove'],fingers=r['n'],
                        intense=r['intense'],neighbor=r['neighbor'])
            hist,cuts = load(bank,r['key'])
            old = prior(hist)
            obs = json.loads((ROOT/'historico'/bank/(r['key']+'.json')).read_text())
            seq = [(a,b,c) for (a,b),c in zip(proposals(hist),obs,strict=True)]
            assert all(a['meta']==c['m'] for a,b,c in seq)
            new = candidate(seq)
            if new:
                new['interval'] = cfg['factor']*new['spread']
            for label,c in cuts.items():
                out = dict(spec,label=label,stop=None,flag='límite')
                if c is not None:
                    t = c['stop']
                    flag = (r['kind'] if not r['T'] else 'antes' if t+1.e-7<r['start']+r['T'] else 'observable')
                    out.update(stop=t,flag=flag)
                    out['38c'] = c.get('38c')
                    for arm,e in [('39C',old),('40C',new)]:
                        out[arm] = e['t90'] if e and e['at']<=t+1.e-7 else None
                yield 'cut',out
            for arm,e in [('39C',old),('40C',new)]:
                bad = bool(e and (not r['T'] or e['at']<r['start']+r['T']-1.e-7))
                yield 'lock',dict(spec,arm=arm,value=e,false=bad)


def summary(rows,events):
    result = {}
    for ref,labels in WINDOWS.items():
        seen = defaultdict(list)
        cuts = [r for r in rows if r['flag']=='observable' and r['T']>10 and r['label'] in labels]
        for r in cuts:
            seen[r['key']].append(r)
        files = []
        for seq in seen.values():
            seq.sort(key=lambda r:r['stop'])
            files.append(dict(seq[0],**{k:next((r[k] for r in seq if r[k] is not None),None) for k in ARMS}))
        ci = paired([dict(r,**{'40':r['40C']}) for r in files],'39C')
        ci['common']['40C'] = ci['common'].pop('40')
        result[ref] = dict(cuts=table(cuts,ARMS),files=table(files,ARMS),paired=ci,
                        margins={k:table([r for r in cuts if r['label']==k],ARMS) for k in labels})
    result['negative'] = {}
    for name in ('control','antes','incompleto'):
        a = [r for r in rows if r['flag']==name]
        result['negative'][name] = {k:dict(n=len(a),issued=sum(r[k] is not None for r in a),
                                          files=len({r['key'] for r in a if r[k] is not None})) for k in ARMS}
    result['locks'] = {}
    for k in ARMS[1:]:
        a = [e for e in events if e['arm']==k]
        valid = [dict(e,**{k:e['value']['t90'] if e['value'] and not e['false'] else None})
                 for e in a if e['T']>0]
        result['locks'][k] = dict(false=sum(e['false'] for e in a),files=len(a),
                 stats=table(valid,(k,))[k],routes=dict(Counter(e['value']['branch'] for e in a if e['value'])))
    return result


if __name__=='__main__':
    data = defaultdict(list)
    for label,row in examples(BANKS):
        data[label].append(row)
    assert len(data['lock'])==2440
    out = {k:summary(*[[r for r in data[s] if r['bank'] in banks] for s in ('cut','lock')])
           for k,banks in [('39B',BANKS[:2]),('39C',BANKS[2:]),('ambas',BANKS)]}
    save(ROOT/'resultadoC.json',out)
    save(ROOT/'cierresC.json',data['lock'])
    write('cortesC',data['cut'])
    print(out['ambas']['locks'])

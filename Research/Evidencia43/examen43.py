"""Examen de primeros cierres sobre manos distintas del desarrollo."""
from collections import defaultdict
from hashlib import sha256
import json
from pathlib import Path
import numpy as np
from diferencias43 import load,ROOT
from banco43 import save
from politica43 import config,timeline,DONE
from salvaguarda41 import timeline as prior

MODES = ('41C','43','43V','43P')


def check():
    here = Path(__file__).resolve().parent
    for root,manifest in ((ROOT,'congelado43.sha256'),(here,'codigo43.sha256')):
        for line in (here/manifest).read_text().splitlines():
            digest,file = line.split()
            assert sha256((root/file).read_bytes()).hexdigest()==digest,file


def placebo(data):
    # Desplazar las trayectorias de cambio dentro del mismo segundo de archivo.
    # Misma longitud cuando es posible. Interpolar los incrementos por desfase
    # desde el final, sin transferir el tiempo, el reposo o el nivel del donante.
    by_tick = defaultdict(list)
    for r,seq in data:
        for x in seq:
            if len(x.get('inc',()))>=7:
                by_tick[x['m']['tick']].append((r['seed'],x))
    for group in by_tick.values():
        for i,(seed,x) in enumerate(group):
            j = (i+len(group)//2)%len(group)
            while group[j][0]==seed:
                j = (j+1)%len(group)
                if j==i:
                    break
            assert group[j][0]!=seed
            donor = group[j][1]['inc']
            z = x['inc'].copy()
            for col in (1,2):
                z[:,col] = np.interp(z[:,0]-z[-1,0],donor[:,0]-donor[-1,0],donor[:,col])
            x['placebo'] = z


def score(r,seq,mode,cfg):
    if mode=='43+':
        from extension43 import extended
        path = list(extended(seq,cfg))
    else:
        path = list(prior(seq,cfg['prior']) if mode=='41C' else timeline(seq,cfg,mode))
    e = path[-1]['event']
    end = r['start']+r['T'] if r['T'] else None
    ok = bool(e and end and e['at']>=end-1.e-7)
    false = bool(e and not ok)
    error = abs(e['t90']-r['T']) if ok else None
    false_state = any(v['state']==DONE and (not end or v['at']<end-1.e-7) for v in path)
    return dict(value=e,ok=ok,fp=false,early=false and bool(end),error=error,hit=ok and error<.5,
                late=e['at']-end if ok else None,wrong_state=false_state,
                state=path[-1]['state'],reason=path[-1]['reason'],
                trace=[[v['at'],v['state'],v['reason'],bool(v['event'])] for v in path])


def run(replica=False):
    check()
    cfg = config()
    result = []
    from replica43 import load as read_extra,DEST
    root = DEST if replica else ROOT
    modes = ('41C','43','43+') if replica else MODES
    if replica:
        here = Path(__file__).resolve().parent
        for line in (here/'replica43.sha256').read_text().splitlines():
            digest,file = line.split()
            assert sha256((here/file).read_bytes()).hexdigest()==digest,file
    for name,bank in ([('otra','examen')] if replica else [('examen43','examen'),('suave','suave')]):
        data = list(read_extra() if replica else load(name))
        if not replica:
            placebo(data)
        for r,seq in data:
            result.append(dict(key=r['key'],seed=r['seed'],bank=bank,group=r['group'],level=r['level'],
                               start=r['start'],T=r['T'],alt=r['alt'],glove=r['glove'],multi=r['n']>1,
                               intense=r['intense'],finger=r['neighbor'],fps=r['fps'],stop=r['stop'],
                               predictions={m:score(r,seq,m,cfg) for m in modes}))
    assert len(result)==(300 if replica else 648) and len(set(r['seed'] for r in result))==(90 if replica else 228)
    assert sum(bool(r['T']) for r in result)==(165 if replica else 330)
    save(root/'cierres.json',result)
    for mode in modes:
        for name in (('examen',) if replica else ('examen','suave')):
            rows = [r['predictions'][mode] for r in result if r['bank']==name]
            errors = [p['error'] for p in rows if p['ok']]
            print(mode,name,len(errors),float(np.mean(errors)) if errors else None,
                  {k:sum(p[k] for p in rows) for k in ('hit','fp','early','wrong_state')})


if __name__=='__main__':
    import sys
    run('replica' in sys.argv)

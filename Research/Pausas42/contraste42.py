"""Hipótesis de Astra para el piloto. Una cifra necesita resolver tres signos simultáneos de duda."""
from politica41 import aligned,visit,UNKNOWN,DONE


def conflict(x):
    if 'net' not in x or x['light']['exc']<=.04:
        return False
    n,c,p = x['net'],x['color'],x['light']
    # La brecha/contraste es un indicio óptico, no una fracción de perfusión calibrada.
    uncertain = c['gap']+c['optical_sd']>=.10*p['exc']
    near = max(c['debt'],n['debt'])>=.07
    split = abs(n['tt']-c['t'])>=1.
    return bool(near and uncertain and split)


def apply(seq,cfg,rule):
    prev = None
    for x in seq:
        v = visit(x,prev,cfg)
        if rule(x,prev if aligned(prev,x) else None) and v['state']==DONE:
            v = dict(v,state=UNKNOWN,event=None,blocked=bool(v['event']),
                     reason='no se puede distinguir una pausa del final')
        yield v
        if v['event']:
            return
        if 'net' in x:
            prev = x


def selective(seq,cfg):
    yield from apply(seq,cfg,lambda x,a:conflict(x))

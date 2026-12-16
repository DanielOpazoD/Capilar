"""Última hipótesis 43A. En un cruce breve la referencia inicial puede solaparse con la recuperación."""
from extension43 import augmented,observations,config,aligned,visit,check,UNKNOWN,DONE
from politica43 import decision


def adapt(x,history,cfg):
    out = augmented(x,history,cfg)
    if not history or not aligned(history[-1],x) or not x.get('signal'):
        return out
    last = history[-1]
    s,c,n = x['signal'],x['color'],x['net']
    old = visit(x,last,cfg['prior'])
    e = old['event']
    # La rama rápida solo admite una cifra ya autorizada por 41C. Los tres
    # relojes se refieren a la misma retirada y a la misma región de contacto.
    if (e and e['t90']<4. and max(c['t'],n['tt'])<4.5 and abs(c['t']-n['tt'])<1.25
            and s['d']<.05 and s['late']<.075 and s['passage']>.85 and
            max(c['debt'],n['debt'])<.07):
        h = check(x,last,history)
        if h and h['debt']<.10:
            tag = 'relojes rápidos concordantes'
            return dict(old,reason=tag,event=dict(e,branch=tag,motion=h))
    if not out['event']:
        return out
    # Ninguna votación tardía compensa por sí misma la falta de prueba óptica.
    if s['passage']<.80 or s['late']>=.10:
        return dict(out,state=UNKNOWN,event=None,reason='nivel óptico aún incierto')
    return out


def adaptive(seq,cfg):
    history = []
    for x in seq:
        out = adapt(x,history,cfg)
        yield out
        if out['event']:
            return
        if 'net' in x:
            history.append(x)


def inspect_adaptive(t,im,precise,rest):
    return list(adaptive(observations(t,im,precise,rest),config()))

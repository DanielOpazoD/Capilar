"""44B. Probar continuidad multivista sin cambiar de pulpejo ni reestimar su color inicial."""
import numpy as np
from politica41 import same
from politica43 import decision
from politica44 import timeline,visit,rapid,UNKNOWN,DONE,conflict


def intermediate(m,observed,x):
    # Siempre comparar con la misma visita intermedia y con los dos extremos.
    # No encadenar saltos sucesivos a lo largo de la grabación.
    b = dict(x['m'],radius=x['m']['radius_px'])
    first = dict(m,tick=b['tick'])
    if (np.linalg.norm(np.subtract(first['contact'],b['contact']))>.65*min(first['radius'],b['radius'])
            or abs(first['onset']-b['onset'])>.12):
        return False
    for h in observed:
        if h['m']['tick']<=m['at'] or not h.get('signal'):
            continue
        a = dict(h['m'],radius=h['m']['radius_px'],tick=b['tick'])
        if same(first,a) and same(a,b):
            return True
    return False


def recover(x,z,history,k,rest,cfg):
    if not z or k not in rest or k not in z['guard'] or not history or conflict(x):
        return None
    a = visit(x,history[-1],cfg['prior']['prior'])
    if not a['event'] or not intermediate(z['m'],history,x):
        return None
    s,c,n = x['signal'],x['color'],x['net']
    v,g = rest[k],z['guard'][k]
    if (not s or g['upper']>=.08 or g['doubt']>=.20 or abs(v['field'])>=.010 or
            abs(v['core'])>=.015 or x['rest'] is None or abs(x['rest'])>=.10*x['light']['exc'] or
            s['passage']<=.70 or abs(c['t']-n['tt'])>=1.25):
        return None
    out = decision(x,history,cfg['prior'],'43')
    if a['event']['t90']>4.50:
        return out['event']
    return a['event']


def repeated(x,z,rest,cfg,tick,last):
    # Deben pasar dos observaciones distintas separadas al menos un segundo.
    if not x or not z:
        return None,last
    k = str(tick)
    e = rapid(z,rest,x,tick,dict(cfg,limit=.010))
    if not e:
        return None,None
    f,v,g = z['clock'][k],rest[k],z['guard'][k]
    if not (g['doubt']<.05 and abs(v['field'])<.10*f['all'] and abs(v['core'])<.12*f['contact']
            and f['verified']>.75 and f['passage']>.80):
        return None,None
    if (last and 1<=tick-last['at']<=2 and abs(e['t90']-last['t90'])<.30
            and last['observed']<x['m']['tick']):
        return e,None
    return None,dict(e,observed=x['m']['tick'])


def candidate(seq,z,rest,cfg,mode='44B'):
    history = []
    bytime = {x['m']['tick']:x for x in seq}
    pending = None
    for out in timeline(seq,z,rest,cfg):
        t = out['at']
        x = bytime.get(t)
        good = x and 'net' in x
        if not out['event'] and out['state'] in (UNKNOWN,DONE):
            e = None
            if mode!='repeticion' and good and out['reason'] in (
                    'desacuerdo de identidad o retirada','referencia de tejido insuficiente'):
                e = recover(x,z,history,str(t),rest,cfg)
            if not e and mode!='continuidad':
                obs = x if good else history[-1] if history and not x else None
                e,pending = repeated(obs,z,rest,cfg,t,pending)
            if e:
                label = 'repetición breve' if e['branch']=='rápido' else 'continuidad espacial'
                out = dict(out,event=dict(e,alternative=label),reason=label,state=DONE)
        else:
            pending = None
        yield out
        if out['event']:
            return
        if good:
            history.append(x)

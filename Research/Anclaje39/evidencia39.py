"""Dos observaciones sobre el mismo pulpejo, sin utilizar el último instante del archivo."""
from math import hypot
import numpy as np
from modelo39 import predict


def anchor(node):
    q = node['obs']
    meta = node['meta']
    return dict(q,onset=meta['onset'],contact=meta['contact'],radius=meta['radius_px'],
                tick=meta['tick'],distance=meta['distance'],confidence=meta['confidence'],
                pad=meta['after'],witness_mass=meta['mass'])


def candidates(timelines,weights=None):
    # Los árboles evalúan cada fila por separado. No se normaliza con otras vistas.
    lists = [[anchor(node) for node in seq if 'obs' in node] for seq in timelines]
    rows = [x for seq in lists for x in seq]
    # predict espera columnas de la observación. Los metadatos se conservan
    # para la identidad, la estimación temporal no recibe el reloj del archivo.
    for j in range(0,len(rows),192):
        block = rows[j:j+192]
        for q,v in zip(block,predict(block,weights),strict=True):
            q.update(v)
    return lists


def same(a,b):
    if a is None or b['tick']-a['tick']>4 or abs(a['onset']-b['onset'])>.12:
        return False
    d = hypot(a['contact'][0]-b['contact'][0],a['contact'][1]-b['contact'][1])
    return d<=.38*min(a['radius'],b['radius']) and max(a['radius'],b['radius'])<1.4*min(a['radius'],b['radius'])


def center(v):
    return float(np.median([v['compact'],v['fraction'],v['phase_history'],v['direct'],v['adjusted']]))


def pair(a,b):
    if not same(a,b):
        return None
    q = dict(b)
    for k in ('signal','witness','exc','regional','contact2','support','evidence'):
        q['min_'+k] = min(a[k],b[k])
    for k in ('compact','fraction','phase_history','phase','direct','adjusted','native','anchor'):
        q['d_'+k] = abs(b[k]-a[k])
        q['mean_'+k] = (b[k]+a[k])/2
    q['clock'] = center(b)
    q['drift'] = abs(q['clock']-center(a))
    q['elapsed'] = b['end']-q['clock']
    q['previous_risk'] = a['risk']
    q['previous_rest'] = a['rest_ratio']
    q['previous_pass'] = a['phase_conf']
    q['previous_end'] = a['end']
    q['peak_glare'] = max(a['glareBody'],b['glareBody'])
    q['relative'] = abs(b['compact']-b['phase_history'])
    return q


def pairs(seq):
    for a,b in zip(seq,seq[1:]):
        p = pair(a,b)
        if p is not None:
            yield p

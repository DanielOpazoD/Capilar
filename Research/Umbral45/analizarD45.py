"""Comprobación del lector de frontera a partir de fotogramas, sin etiquetas de simulación."""
from analizarB45 import cached,convert,extract,read,prior,observations,config,predict
from doble45 import decide,scale


def measure(t,im,raw,rest,include_e=False):
    seq = convert(cached(t,im,raw,rest))
    z = read(t,im,raw,rest)
    inp = extract(seq,z,t[-1])
    path = list(prior(seq,inp['w'],inp['rest'],config()['previous']))
    views = observations(seq,inp)
    es = predict(path,views,inp['m'])
    es['45D'] = decide(path[-1]['event'] if path else None,views,z,scale())
    if include_e:
        from consenso45 import event
        es['45E'] = event(path[-1]['event'] if path else None,views,z)
    return es


def compare(path):
    """Reproducir la cifra con el prefijo físico en memoria antes de mostrarla."""
    import numpy as np
    from banco45 import decode,initial_frame
    from analizarB45 import matches
    from examenE45 import check
    check()
    t,im,raw = decode(path)
    if not len(t) or t[-1]<7. or not np.isfinite(t).all() or np.any(np.diff(t)<=0.):
        return {}
    rest = initial_frame(path)
    values = measure(t,im,raw,rest,True)
    validated = {}
    for tick in {e['at'] for e in values.values() if e}:
        n = np.searchsorted(t,tick+1.e-7,side='right')
        validated[tick] = measure(t[:n],im[:n],raw[:n],rest,True)
    result = {}
    for k,e in values.items():
        q = validated[e['at']][k] if e else None
        result[k] = q if matches(e,q) else None
    return result

"""Decisión por archivo. No recibe etiquetas, nombre, duración verdadera ni otros videos."""
from functools import lru_cache
from hashlib import sha256
import json
from observar36 import ROOT
from red36 import SEEDS as PRIMARY
from causal36 import SEEDS as ALT


def fingerprints():
    files=[ROOT/'pesos'/f'{k}-{s}.pt' for k,q in [('prefijo',PRIMARY),('historia',ALT)] for s in q]
    return {f.name:sha256(f.read_bytes()).hexdigest() for f in files}


@lru_cache(1)
def load():
    policy=json.loads((ROOT/'politica.json').read_text())
    if fingerprints()!=policy['hashes']:
        raise ValueError('Los modelos no corresponden a esta política')
    return policy


def decision(q,p):
    if q.get('reason'):
        return dict(status=q['reason'])
    score=.60*q['signal']+.40*q['witness']
    value=p['mix']*q['time']+(1.-p['mix'])*q['history']
    dispersion=.5*q['std']+.3*abs(q['time']-q['history'])+.2*abs(q['time']-q['old'])
    out=dict(strength=score,uncertainty=dispersion)
    if score<=p['floor'] or q['signal']<=3. or q['witness']<=1.5:
        return dict(out,status='sin evidencia suficiente de recuperación local')
    if (q['passed']<=2. or q['crossed']<=1.25 or q['future']>=.10
            or value+.25>q['end'] or value<=0.):
        return dict(out,status='cruce pendiente o incierto')
    if (q['steady']+q['plateau'])*.5 < -2.:
        return dict(out,status='color todavía inestable')
    out['candidate']=value
    if dispersion>p['limit']:
        return dict(out,status='incertidumbre alta')
    return dict(out,status='medido',final=value,radius=p.get('factor',1.)*dispersion)


def strict(q,result):
    return ('final' in result and q['steady']>0. and q['plateau']>0.
            and result['final']+result['radius']<=q['end'])

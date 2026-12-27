"""Corrección de los estimadores temporales y detector separado de riesgo de cruce pendiente."""
from functools import lru_cache
import numpy as np
from scipy.special import expit
from prefijos39 import ROOT

# Las dos comparaciones con el reposo previo quedan excluidas de la regresión.
REST = ('rest_gap','rest_ratio')


def temporal(q):
    fields = {k:v for k,v in q.items() if k not in REST}
    base = (q['time']+q['history'])/2
    long = np.array([q['compact'],q['phase_history'],q['fraction']])
    # El tiempo inicial se elige únicamente mirando las tres estimaciones visibles.
    center = np.median(long)
    gate = np.clip((center-7.)/4.,0.,1.)
    anchor = (1.-gate)*base+gate*center
    fields.update(anchor=anchor,raw=base,center=center,range_clocks=np.ptp(long),
                  sd_clocks=np.std(long),elapsed=q['end']-center,ratio=center/q['end'],
                  phase_delta=q['phase']-q['phase_history'],
                  scale_delta=q['compact']-base,imbalance=q['fraction']-q['compact'],
                  lag=q['end']-q['phase'],gap_clock=q['phase_history']-q['fraction'])
    return fields


def matrix(items,names,with_rest=False):
    if not with_rest and set(names).intersection(REST):
        raise ValueError('El reposo solo puede vetar')
    return np.array([[z[k] for k in names] for z in items],dtype='d')


def export(model):
    # Árboles numéricos de sklearn. El lector no deserializa código.
    chunks,starts = [],[]
    offset = 0
    for tree, in model._predictors:
        n = tree.nodes
        assert not n['is_categorical'].any()
        chunks.append(np.column_stack([n['feature_idx'],n['num_threshold'],n['left']+offset,
                                      n['right']+offset,n['is_leaf'],n['value']]))
        starts.append(offset)
        offset += len(n)
    return dict(tree=np.vstack(chunks),starts=np.array(starts),base=model._baseline_prediction.ravel())


def score(x,model):
    t = model['tree']
    indices = np.broadcast_to(model['starts'],(len(x),len(model['starts'])))
    for _ in range(32):
        leaf = t[indices,4]>.5
        if leaf.all():
            return model['base'][0]+t[indices,5].sum(1)
        value = np.take_along_axis(x,t[indices,0].astype(int),axis=1)
        child = np.where(value<=t[indices,1],t[indices,2],t[indices,3])
        indices = np.where(leaf,indices,child.astype(int))
    raise ValueError('Árbol inválido')


@lru_cache(1)
def models():
    with np.load(ROOT/'arboles.npz',allow_pickle=False) as f:
        return {k:f[k] for k in f.files}


def predict(rows,weights=None):
    if not rows:
        return []
    model = models() if weights is None else weights
    signals = [temporal(q) for q in rows]
    clock = matrix(signals,model['names'].tolist())
    veto = np.column_stack([clock,matrix(rows,REST,with_rest=True)])
    out = []
    for name in ('time','residual','risk'):
        params = {k:model[name+'_'+k] for k in ('tree','starts','base')}
        out.append(score(veto if name=='risk' else clock,params))
    return [dict(direct=float(d),adjusted=float(z['anchor']+a),risk=float(expit(c)),
                 native=float(z['raw']),anchor=float(z['anchor']),delta=float(z['range_clocks']))
            for d,a,c,z in zip(*out,signals,strict=True)]

"""Aprendizaje por mano y por prefijo. Prohibido cargar ajustes, pruebas o controles de examen."""
from collections import Counter
import os
import numpy as np
from sklearn.ensemble import HistGradientBoostingRegressor,HistGradientBoostingClassifier
from observar39 import examples,ROOT,save
from modelo39 import REST,temporal,matrix,export,score


def samples(bank):
    if bank not in ('curso','formar'):
        raise ValueError('Banco fuera de formación')
    for spec,views in examples(bank):
        usable = [v for v in views if 'obs' in v]
        if not usable:
            continue
        for v in usable:
            q = v['obs']
            yield (spec['key'],q,spec['T'] or 0.,(.40 if bank=='curso' else 1.)*7./len(usable))


def fit(path,records):
    rows = [q for _,q,_,_ in records]
    fields = [temporal(q) for q in rows]
    names = sorted(fields[0])
    x = matrix(fields,names)
    y = np.array([r[2] for r in records])
    w = np.array([r[3] for r in records])
    end = np.array([q['end'] for q in rows])
    baseline = np.array([z['anchor'] for z in fields])
    assert np.isfinite(x).all() and np.all(w>0.)
    weights = {'names':np.array(names)}
    # Una ventana puede ser de riesgo aunque los indicios ya parezcan estables.
    bad = (y==0.) | (end-y<.9)
    use = (y>0.) & (end-y>=-2.)
    settings = dict(learning_rate=.065,max_iter=145,max_leaf_nodes=12,min_samples_leaf=16,
                    l2_regularization=1.,early_stopping=False,max_features=.65)
    for i,name in enumerate(('time','residual','risk')):
        if name=='risk':
            f = HistGradientBoostingClassifier(**settings,random_state=39143)
            inputs = np.column_stack([x,matrix(rows,REST,with_rest=True)])
            f.fit(inputs,bad,sample_weight=w*np.where(y==0.,1.7,1.))
        else:
            f = HistGradientBoostingRegressor(**settings,random_state=39131+i,
                                              loss='absolute_error' if i else 'squared_error')
            inputs = x
            target = y if not i else y-baseline
            f.fit(x[use],target[use],sample_weight=w[use])
        nodes = export(f)
        actual = f.decision_function(inputs) if name=='risk' else f.predict(inputs)
        np.testing.assert_allclose(score(inputs,nodes),actual,atol=1.e-9)
        weights.update({name+'_'+k:a for k,a in nodes.items()})
    with path.with_suffix('.part').open('wb') as dest:
        np.savez_compressed(dest,**weights)
    path.with_suffix('.part').replace(path)
    return dict(videos=len({k for k,*_ in records}),curvas=len(rows),tiempo=int(use.sum()),
                riesgo=int(bad.sum()),estancadas=int((y==0.).sum()),columnas=len(names))


def main():
    if (ROOT/'politica.json').exists():
        raise FileExistsError('Política ya cerrada')
    records = [item for b in ('curso','formar') for item in samples(b)]
    stats = fit(ROOT/'arboles.npz',records)
    save(ROOT/'formacion.json',stats)
    print(stats)


if __name__=='__main__':
    main()

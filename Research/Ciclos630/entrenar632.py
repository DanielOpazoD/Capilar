"""Ajustar una segunda lectura con 627 y la primera mitad de d630. Nada de examen."""
from pathlib import Path
import json
import numpy as np
from sklearn.ensemble import HistGradientBoostingClassifier, HistGradientBoostingRegressor

from entrenar_selector630 import export
from fusion632 import features, FIELDS
from inferir631 import inputs, cached, TEST
from banco630 import CAMERAS


def examples(bank):
    y = json.loads((inputs(bank)/f'{bank}.json').read_text())
    a,f,g = cached(bank)
    x,valid = features(a,f,g)
    if bank.startswith('d630'):
        valid &= np.array([r['grupo'] < 8600512 for r in y])
        weight = 1/3
    else:
        weight = 0.5 if bank.startswith(('luz', 'tono')) else 1.
    t = np.array([r['verdad'] or 0 for r in y])
    valid &= (x[:,66]>0) & (x[:,66]<8.6)
    return x[valid], t[valid], np.full(valid.sum(), weight)


def fit(dest):
    series = TEST + tuple('d630'+s for s in CAMERAS)
    x, y, w = (np.concatenate(d) for d in zip(*(examples(b) for b in series), strict=True))
    yes = y > 0
    cfg = dict(max_iter=130, learning_rate=0.075, max_leaf_nodes=12,
               min_samples_leaf=35, l2_regularization=1.5, early_stopping=False,
               random_state=632)
    cls = HistGradientBoostingClassifier(**cfg).fit(x, yes, sample_weight=w)
    # Corregir la combinación antes que predecir el tiempo desde cero.
    time = x[:,66] + 0.45*(x[:,67]-x[:,66]).clip(-0.7,0.7)
    d = (y - time).clip(-0.55,0.55)
    bias = HistGradientBoostingRegressor(**cfg,loss='absolute_error')
    bias.fit(x[yes],d[yes],sample_weight=w[yes])
    data = dict(version=632,fields=FIELDS,series=series,firstExcluded=8600512,
                n=len(x),positive=int(yes.sum()),
                trees=[export(cls,x,cls.decision_function(x)), export(bias,x,bias.predict(x))])
    with dest.open('x') as out:
        json.dump(data,out,separators=(',',':'),allow_nan=False)
    print('Ajuste',len(x),int(yes.sum()))


if __name__=='__main__':
    fit(Path(__file__).with_name('Pesos632.json'))

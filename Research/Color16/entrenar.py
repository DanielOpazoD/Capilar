"""Fijar los modelos a partir del desarrollo y de la calibración, sin abrir las pruebas."""
from collections import Counter
import json
from pathlib import Path
import sys

from datos import training,panel,require,digest
from modelo import fit,calibrate,optics,alarm,SETS


def train(root):
    old=training(root/'archivo.jsonl')
    require(len(old)==2194,'Histórico incompleto')
    extra,lab,_=panel(root,'refuerzo')
    require({s.seed for s in old}.isdisjoint(int(l['seed']) for l in lab.values()),'Semilla repetida')
    train=sorted([s for s in old+extra if s.x],key=lambda s:s.key)
    cal,_,_=panel(root,'calibracion')
    require({s.seed for s in train}.isdisjoint(s.seed for s in cal),'Fuga de calibración')
    model_light=optics(train)
    threshold=alarm(model_light,cal)
    info=dict(historicas=len(old),refuerzo=len(extra),entrenadas=len(train),
              semillas_entrenadas=len({s.seed for s in train}),etiquetas_luz=Counter(
                s.lab.get('brillo','sin_etiqueta') for s in train),
              calibracion=Counter(s.raw['state'] for s in cal if s.x),
              calibracion_luz=sum(s.x is not None and s.lab.get('brillo')=='ninguno' for s in cal),
              umbral=threshold,modelos={})
    dest=root/'modelos'
    dest.mkdir(exist_ok=True)
    for label,n in SETS.items():
        model=calibrate(fit(train,n),cal)
        if label=='color':
            model.update(optics=model_light,threshold=threshold)
        path=dest/(label+'.json')
        path.write_text(json.dumps(model,allow_nan=False,separators=(',',':'),sort_keys=True)+'\n')
        info['modelos'][label]=dict(estable=model['stable'],resto=model['uncertain'],sha256=digest(path))
    (root/'ajuste.json').write_text(json.dumps(info,indent=2,sort_keys=True)+'\n')
    return info


if __name__=='__main__':
    print(train(Path(sys.argv[1])))

"""48C. Comprobar que una mínima perturbación de la referencia no decide por sí sola."""
import numpy as np
from motor48 import apply,describe,weights
from nucleo48 import central,predict,validate

def challenge(z,m):
    # Alterar el contraste del pulpejo frente a la falange sin modificar
    # ningún píxel posterior a la retirada ni la hora de confirmación.
    margin = []
    for sign in (-1.,1.):
        pre = z['rest'].copy()
        pre[:50,0] += sign/255.
        pre[:50,2] -= sign/255.
        altered = dict(z,rest=np.clip(pre,0.,1.))
        for extractor in (describe,central):
            d = extractor(altered)
            if not d or not d['has']:
                return []
            margin.append(predict(d,m)[2])
    return margin

def variants(old,z):
    m = weights()
    timed,_ = apply(old,z,None,m)
    first,detail = apply(old,z,describe(z),m)
    b,h = validate(old,z,first,detail,m)
    c = b
    if b and b['branch']=='huella 48':
        safety = challenge(z,m)
        h = dict(h,prueba_reposo=safety)
        if len(safety)!=4 or min(safety)<.90:
            c = timed
            h['motivo'] = 'sensible al color de reposo'
        else:
            h['motivo'] = 'estable en núcleo y reposo'
    return {'47':old,'48T':timed,'48':first,'48B':b,'48C':c},h

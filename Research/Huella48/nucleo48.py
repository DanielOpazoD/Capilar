"""Control de sensibilidad. ¿Cambia la cifra si se retira el anillo exterior?"""
import numpy as np
from motor48 import describe,inference,weights
from observar48 import EPS

# Mantener la forma de entrada y extender el valor del parche interior más próximo
# en vez de introducir tejido vecino o ceros. Nunca contar copias como observaciones.
_axis = np.array([1,1,2,3,3])
inner = (5*_axis[:,None]+_axis[None,:]).ravel()

def central(z):
    a = {}
    for k in ('rgb','rest'):
        if k in z:
            u = np.array(z[k],copy=True)
            for i in (0,25):
                u[...,i:i+25,:] = z[k][...,i+inner,:]
            a[k] = u
    return describe(dict(z,**a))

def predict(d,m):
    return [float(x[0]) for x in inference({k:np.atleast_1d(v)[None] for k,v in d.items()},m,'espacial')]

def validate(old,z,e,diagnosis,m):
    """Dos permisos anidados sobre el mismo reloj. No se adelanta una cifra antigua."""
    from motor48 import apply
    if not e or e['branch']!='huella 48':
        return e,diagnosis
    u = central(z)
    tag = dict(diagnosis)
    if u:
        t,sd,p = predict(u,m)
        tag.update(apoyo_central=p,sensibilidad_s=abs(t-e['t90']))
        if diagnosis['indice']>=.99 and p>=.96 and tag['sensibilidad_s']<.5:
            tag['motivo'] = 'huella estable al retirar el borde'
            return e,tag
    tag['motivo'] = 'sin acuerdo con el núcleo'
    prior,_ = apply(old,z,None,m)
    return prior,tag

def decide_b(old,z):
    from motor48 import apply
    m = weights()
    return validate(old,z,*apply(old,z,describe(z),m),m)

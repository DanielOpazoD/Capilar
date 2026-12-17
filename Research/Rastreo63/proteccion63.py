"""Protección posterior. Solo puede retirar propuestas nuevas de 63."""
from hashlib import sha256
import numpy as np
from evidencia63 import core
from pixeles61 import CLOCK
from ajustar63 import HERE,signature,verify

def obstruction(z,raw,q):
    # Inspeccionar el trayecto entero hasta el borde superior del posible cruce.
    near=CLOCK[None]<=q['estimate'][:,None]+.50
    flash=core(raw['spec'])
    spread=(flash>=.095).sum(2)>=3
    veil=np.median(flash,2)>=.04
    # Comprobación independiente ante una estimación demasiado baja de la luz.
    # Un aumento amplio de los tres canales respecto al reposo puede borrar el contraste.
    center=z['z'][:,:,4:16,4:20].astype('f')
    rest=z['zr'][:,None,4:16,4:20].astype('f')
    gain=((center/255.)**2.2-(rest/255.)**2.2).min(-1)
    rise=(gain>.075).mean((2,3))>=.25
    return (near&(spread|veil|rise)).any(1)

def protect(z,raw,q,prior,out):
    veto=obstruction(z,raw,q)
    final=list(out)
    for j,i in enumerate(z['index']):
        if prior[i] is None and veto[j]:final[i]=None
    return final

def second_lock():
    h=sha256(signature().encode())
    for k in ('Adenda.md','coincidente63.py','proteccion63.py','replica63.py'):
        h.update((HERE/k).read_bytes())
    return h.hexdigest()

def check():
    p=verify()
    if second_lock()!=(HERE/'proteccion.sha256').read_text().strip():raise ValueError('Cambió la protección de 63.')
    return p

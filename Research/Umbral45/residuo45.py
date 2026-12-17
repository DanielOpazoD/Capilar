"""Veto por la huella cromática. Ningún reloj ni propuesta lee la imagen de reposo."""
import numpy as np
from optica45 import channels


def reference(z):
    if z is None or 'rest' not in z or float(z['rest_support'])<.32:
        return None
    m = z['m']
    t = z['at']-m['onset']
    good = (z['support']>=.4)&(z['spread']<1.25)
    early = good&(t>=.49)&(t<=1.5)
    if early.sum()<5:
        return None
    delta = channels(z['rgb'][:,:86])-channels(z['rest'][:86])
    origin = np.median(delta[early],0)
    return z['at'],good,delta,origin


def residual(ref,at):
    if ref is None:
        return None
    t,good,delta,origin = ref
    ix = good&(t<=at+1.e-7)&(t>at-2.)
    if ix.sum()<12 or at-t[ix][-1]>.3:
        return None
    last = np.median(delta[ix],0)
    # Se elimina el desplazamiento cromático común utilizando dos regiones
    # alejadas del punto de contacto. No se divide por parches oscuros.
    def ratio(region,area,blue):
        x = origin[region]-np.median(origin[area],0)
        y = last[region]-np.median(last[area],0)
        if blue:
            start = np.median(x[:,2])
            return float(np.median(y[:,2])/start) if start>.035 else None
        weight = np.maximum(x[:,1:3],0.).clip(0.,.25)
        denom = (weight*x[:,1:3]).sum()
        if denom>.12:
            return float((weight*y[:,1:3]).sum()/denom)
    return dict(blue=ratio(slice(0,50),slice(50,86),True),
                proximal=ratio(slice(0,50),slice(50,68),True),
                tip=ratio(slice(25,50),slice(50,86),False))


def veto(ref,at):
    a = residual(ref,at)
    if not a or any(x is None or not np.isfinite(x) for x in a.values()):
        return True
    return not (-.10<a['blue']<.085 and a['proximal']<.105 and a['tip']<.115)

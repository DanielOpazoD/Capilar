"""Riesgo condicional por reloj. Separar por completo segundos y admisión."""
import numpy as np

def blend(c,pred):
    b = c[:,0]
    _,risk,hit = np.split(pred[:,7:],3,axis=1)
    merit = hit-.4*risk
    w = np.exp(22.*(merit-merit.max(1,keepdims=True)))
    # No duplicar la voz del lector de partida. Las dos estimaciones
    # de la misma red comparten una ponderación inicial reducida.
    w[:,:2] *= .5
    w[:,-2:] *= .125
    w /= w.sum(1,keepdims=True)
    # La diferencia de méritos es pareada. No sumar probabilidades de
    # relojes dependientes como si fueran evidencias independientes.
    shift = .45*(w*(c-b[:,None])).sum(1)+1.10*pred[:,0]
    shift -= .075*np.clip((b-1.5)/4.,0.,1.)
    return b+shift.clip(-.54,.54),w,risk,hit

def permit(c,pred,info,stats,post,g):
    age,_,risk,hit = blend(c,pred)
    lo,gap,tilt,sat,p1,p2,pr = g[:,-7:].T
    ok = (g[:,0]>.5)&(np.minimum(g[:,7],g[:,13])>2.)&(abs(g[:,9]-g[:,15])<.15)
    ok &= (np.max(abs(g[:,[2,3,9,15]]),1)<.22)&(sat<.03)&(lo>.22)
    ok &= (post[:,3]<.10)&(post[:,6]>.17)&(np.max(post[:,[13,18,23,28]],1)<.105)
    ok &= (g[:,19]>.87)&(pred[:,3]>.80)&(hit[:,0]>.54)&(risk[:,0]<.65)
    ok &= (info[:,0]>.50)&(stats[:,-1]>.48)&(age<5.)&(age>0.)
    return ok

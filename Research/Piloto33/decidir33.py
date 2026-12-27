"""Dos decisiones separadas. Estimar T90 y, solo con anatomía confirmada, recuperar abstenciones."""
import json
import numpy as np
from red33 import ARMS
from series33 import ROOT


def design(prior,pred):
    return np.column_stack([prior,pred[:,:,0]])


def evidence(score,pred):
    # Regla de confianza del conjunto. No interpreta logits como probabilidades.
    pred=pred[:,:len(ARMS)]
    signal=np.mean(pred[:,:,1],axis=1)-.45*np.std(pred[:,:,1],axis=1)
    quality=signal+.20*np.clip(score,-6.,3.)
    disagreement=np.sqrt(pred[:,:,0].var(1)+(pred[:,:,4]**2).mean(1))
    scale=.13+.31*pred[:,:,2].mean(1)+.54*disagreement+.2*pred[:,:,3].mean(1)
    return quality,disagreement,scale


def apply(prior,keep,score,info,pred,policy):
    if policy['arms']!=['previo',*ARMS,'extra']:
        raise ValueError('Orden de modelos distinto')
    t=design(prior,pred)@np.asarray(policy['weights'])
    strength,spread,scale=evidence(score,pred)
    safe=(info[:,4]<=10.)&(info[:,5]>=.65)&(info[:,6]>=.65)&(info[:,7]>=.65)
    added=(~keep)&safe&(score>policy['floor'])&(strength>policy['cut'])&(spread<policy['spread'])
    if not np.isfinite(t).all() or (t<=0.).any():
        raise ValueError('Tiempo inválido')
    return t,added,scale*policy.get('factor',1.)


def load():
    return json.loads((ROOT/'politica33.json').read_text())

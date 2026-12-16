"""Política por archivo. Las únicas variables de entrada son observables de ese video."""
import json
import numpy as np
from rejilla34 import ROOT
from red34 import ARMS


def load():
    return json.loads((ROOT/'politica.json').read_text())


def features(q,x):
    # Armado (archivo, brazo, semilla, salida). Cantidades en segundos salvo logits.
    mu=x.mean(2)
    t=mu[:,:,0]
    y=np.column_stack([q['prior'],q['clock'],t])
    sd=x[:,:,:,0].std((1,2))
    conf=x[:,:,:,1].mean((1,2))-.45*x[:,:,:,1].std((1,2))
    # La confianza auxiliar exige evidencia de señal en los dos lectores.
    proof=conf+.22*np.clip(q['strength'],0.,6.)
    spread=.11+.29*mu[:,:,2].mean(1)+.46*sd+.23*np.abs(mu[:,:,3]-mu[:,:,4]).mean(1)
    spread+=.16*abs(q['clock']-t.mean(1))
    return y,proof,sd,spread


def design(y,variant):
    # Interpolación continua según la estimación preliminar, nunca el T90 de referencia.
    if variant=='simple':
        return y[:,None,:],np.ones((len(y),1))
    if variant!='suave':
        raise ValueError('Combinación desconocida')
    pred=.55*y[:,1]+.45*y[:,3:5].mean(1)
    nodes=np.array([1.8,4.5,6.9,9.2])
    factors=np.stack([np.interp(pred,nodes,e) for e in np.eye(len(nodes))],1)
    return y[:,None,:]*factors[:,:,None],factors


def blend(y,params):
    z,b=design(y,params['variant'])
    return (z*np.asarray(params['weights'])[None]).sum((1,2))+b@np.asarray(params['offset'])


def eligible(q,spread,renewed):
    info=q['info']
    anatomy=(info[:,4]<=10.)&(info[:,5]>=.65)&(info[:,6]>=.65)&(info[:,7]>=.65)
    common=anatomy&q['rest']&q['timing']&(q['score']> -4.25)&(q['strength']>1.40)&(spread<1.10)
    if renewed:
        return common&(q['strength']>3.00)&(q['score']>0.)&(spread<.90)
    return common&~q['admit']


def predict(q,x,policy,*,legacy=False,renewed=False):
    if policy['arms']!=list(ARMS):
        raise ValueError('Conjunto de modelos incompatible')
    y,proof,sd,spread=features(q,x)
    joint=blend(y,policy['clock'])
    from confianza34 import weight,inputs
    if policy.get('adaptive'):
        w=weight(inputs(q,x),policy['adaptive'])
        joint=q['clock']+w*(joint-q['clock'])
    value=blend(y,policy['historical']) if legacy else joint
    selected=eligible(q,sd,renewed)&(proof>policy['threshold'])
    if renewed:
        selected=selected&policy['contour']&(proof>policy['edgeCut'])
    if legacy:
        selected[:]=False
    admitted=selected if renewed else q['admit']|selected
    if not np.isfinite(value).all() or np.any(value<=0.):
        raise ValueError('Tiempo no válido')
    return dict(value=value,joint=joint,added=selected,admit=admitted,proof=proof,
                radius=spread*policy.get('factor',1.))


def direct(path,o,policy,renewed=False,attention=False):
    from referencia34 import single
    from rejilla34 import grid
    from red34 import infer
    g=grid(o)[None]
    q=single(path,o)
    from confianza34 import optical
    q['optics']=optical(g)
    trials=[]
    maps=None
    for arm in ARMS:
        if attention and arm=='mapa':
            pred,w=infer(g,arm,attention=True)
            maps=w[0].mean(-1).reshape(len(g[0]),5,5)
        else:
            pred=infer(g,arm)
        trials.append(pred)
    if renewed:
        # La recuperación ya comprobó el reposo antes de generar o.
        q['rest'][0]=True
    from retirada34 import confirm
    q['timing']=np.array([False])
    if renewed or (q['rest'][0] and not q['admit'][0]):
        q['timing'][0]=confirm(path,o['onset'])['ok']
    out=predict(q,np.stack(trials,1),policy,renewed=renewed)
    out['mapa']=trials[ARMS.index('mapa')][:,:,0].mean(1)
    return out,maps,q

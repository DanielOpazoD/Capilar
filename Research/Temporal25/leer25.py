"""Estimación experimental, sin acceso a las etiquetas sintéticas."""
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor
import argparse
import json
import joblib
import numpy as np
from estado25 import invert,basis
from senal25 import signal
from ajustar25 import fit


def path_estimate(obs,state):
    cs,sn = np.cos(np.radians(obs['pose'][2])),np.sin(np.radians(obs['pose'][2]))
    x,y,r = obs['tip']
    center = [x,y]+r*obs['pose'][3:]
    return center+r*(state['position']@np.array([[cs,sn],[-sn,cs]]))


def readout(s,model):
    t = s['t']
    raw = s['raw']
    learned = signal(model,s)
    early = t<t[0]+.21
    amp = float(np.median(raw[early]))
    other = float(np.median(learned[early]))
    info = dict(power=amp,learnedPower=other)
    if amp<.14 or other<.11:
        return dict(info,reason='amplitud')
    mixture = .65*raw/amp+.35*learned/other
    outcome = fit(t,mixture)
    if outcome is None:
        return dict(info,reason='ajuste')
    info.update(outcome)
    if outcome['error']>.21 or outcome['scale']>2.5 or outcome['duration']>.74*t[-1]:
        return dict(info,reason='ajuste')
    return dict(info,value=outcome['duration'],reason='cifra')


def withheld(obs,model):
    # Cinco parches no participan en la inversión. Para predecir su verde,
    # se utiliza solo el rojo del mismo instante y el color de reposo final.
    ids = [0,8,12,16,24]
    result = {}
    for label,options in [('joint',{}),('noShine',dict(glare=False)),('noMotion',dict(motion=False)),
                          ('noTime',dict(temporal=False))]:
        s = invert(obs,hold=ids,**options)
        x = np.column_stack([s['raw'],s['exposure'],s['displacement']])
        expected = np.einsum('pck,tk->tpc',basis(s['base'])[ids],x)
        if label!='noShine':
            red = s['delta'][:,ids,0]-expected[:,:,0]
            expected[:,:,1] += np.maximum(0,red)/s['hue'][0]
        dev = abs(expected[:,:,1]-s['delta'][:,ids,1])
        result[label] = float(np.mean(dev[s['t']<=6.]))
    return result


def infer(obs,model,ablate=False,detail=False):
    vote = float(obs['vote'])
    out = dict(vote=vote)
    if 't' not in obs:
        return dict(out,reason='seguimiento')
    t = obs['t']
    if len(t)<24 or t[0]>.85 or t[-1]<10 or np.max(np.diff(t))>.85:
        return dict(out,reason='tiempo')
    state = invert(obs)
    xy = path_estimate(obs,state)
    if detail:
        out['curves'] = dict(t=t.round(3).tolist(),b=state['raw'].round(4).tolist(),
                      g=state['glint'][:,:25].mean(axis=1).round(4).tolist(),
                      light=state['exposure'][:,1].round(4).tolist(),xy=xy.round(3).tolist(),
                      tracked=obs['xy'].round(3).tolist())
    out.update(onset=float(obs['onset']),gloss=float(np.max(state['glint'][:,:25])),
               conditioning=float(state['condition']))
    result = readout(state,model)
    if ablate:
        out.update(withheld=withheld(obs,model),ungated=result.get('value'))
        if vote>=.72:
            for key,option in [('noShine','glare'),('noMotion','motion'),('noTime','temporal')]:
                out[key] = readout(invert(obs,**{option:False}),model).get('value')
            out['rawOnly'] = (fit(t,state['raw']) or {}).get('duration')
    if vote<.72:
        result.pop('value',None)
        result['reason'] = 'sin evidencia'
    return dict(out,**result)


def init(root):
    global MODEL
    MODEL = joblib.load(root/'senal.joblib')


def predict(job):
    path,ablate = job
    with np.load(path) as f:
        obs = dict(f)
    old = float(obs.pop('baseline'))
    ans = infer(obs,MODEL,ablate,True)
    return dict(key=path.stem,hash=str(obs['digest']),old=old if np.isfinite(old) else None,**ans)


if __name__=='__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('root',type=Path)
    parser.add_argument('split')
    parser.add_argument('--ablate',action='store_true')
    args = parser.parse_args()
    files = sorted((args.root/args.split/'cache').glob('*.npz'))
    if not files:
        raise ValueError('Faltan videos')
    with ProcessPoolExecutor(7,initializer=init,initargs=(args.root,)) as pool, (args.root/args.split/'pred.jsonl').open('x') as f:
        for row in pool.map(predict,((p,args.ablate) for p in files),chunksize=3):
            print(json.dumps(row,allow_nan=False),file=f)
    print(args.split,len(files),flush=True)

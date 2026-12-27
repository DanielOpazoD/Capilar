"""Control destructivo del orden temporal del RGB. Sin volver a seleccionar una región."""
from rasgos import features
from riesgo import screen,predict,scale,values,read,nail_scores,TRAIN,CAL
import json,joblib,numpy as np,os
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor
from banco import SEEDS

def shuffle(pair):
    i,path=pair
    z=dict(np.load(path))
    if 'c' not in z:return None,100.
    from riesgo import anatomy
    rng=np.random.default_rng(700001+i)
    z['c']=z['c'][rng.permutation(len(z['c']))]
    return features(z),anatomy(z)
if __name__=='__main__':
    forest,error,k,keys=joblib.load('motor.joblib')
    results={}
    for seed in SEEDS:
        a=read(str(seed))
        inputs=sorted(Path('traces',str(seed),'original').glob('*.npz'))
        with ProcessPoolExecutor(int(os.getenv('THREADS','4'))) as pool:
            out=list(pool.map(shuffle,enumerate(inputs),chunksize=10))
        a['x']=np.array([[v[n] for n in keys] if v else [0]*len(keys) for v,_ in out])
        raw=predict(forest,a)
        gate=screen(a,raw,np.array([n for _,n in out]))
        results[seed]=dict(n=len(inputs),exploratorio=int(sum(gate)),estricto=int(sum(gate&(k*scale(error,a,raw)<=.49))))
    print(json.dumps(results,indent=2))

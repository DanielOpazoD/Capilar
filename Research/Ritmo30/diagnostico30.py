"""Diagnóstico retrospectivo. Ningún coeficiente de este archivo se usa en Capilar 30."""
import sys
import json
from pathlib import Path
import numpy as np
from evaluar26 import group_by_scene,read
from optica27 import decompose,encode,AXIS


def traces(o):
    d=decompose(o)
    z={}
    t=np.arange(3.25,12.51,.25)
    for k in ('raw','y','residual'):
        x=d[k].mean(1)
        z[k]=np.interp(t,d['t'],x[:,1]-x[:,0])
    a=encode(d)
    z['codificado']=np.interp(t,AXIS,a[:,3])
    z['codificado_residual']=np.interp(t,AXIS,a[:,3+36])
    return z


def test(x):
    # Filtro regularizado por familia, con la escena de prueba excluida.
    # Se usan las diferencias firmadas dentro del trío para evitar que la
    # amplitud propia de un dedo permita predecir su T90.
    n=len(x)
    pred=[]
    for i in range(n):
        tr=x[np.arange(n)!=i]
        dif=tr[:,2]-tr[:,0]
        mu=dif.mean(0)
        cov=np.cov(dif.T)
        w=np.linalg.solve(cov+np.eye(len(mu))*(.10*np.trace(cov)/len(mu)+1.e-11),mu)
        pred.append((x[i]-x[i].mean(0))@w*3/max(1.e-12,w@mu))
    y=np.asarray(pred)
    d=y[:,2]-y[:,0]
    return dict(n=n,ordered=int(np.all(np.diff(y,axis=1)>0,axis=1).sum()),
                endpoints=int((d>0).sum()),meanGap=round(float(d.mean()),5),
                maeGap=round(float(abs(d-3.).mean()),5),rms=round(float(np.sqrt(np.mean((x[:,2]-x[:,0])**2))),7))


def evaluate(g):
    folder=g/'sensor29'
    groups=group_by_scene(read(folder/'truth.jsonl',1152).values())
    report={}
    for tag in ('fija0','fija1','local0','local1','global0','global1'):
        data=[]
        for group in groups:
            triple=[]
            for k in range(3):
                r=group[tag+str(k)]
                with np.load(folder/'cache'/(r['key']+'.npz')) as f:
                    if str(f['digest'])!=r['hash']:
                        raise ValueError('Registro inconsistente')
                    triple.append(traces(dict(f)))
            data.append(triple)
        report[tag]={k:test(np.stack([[item[k] for item in row] for row in data])) for k in data[0][0]}
        print(tag,[(k,v['ordered'],v['endpoints'],v['rms']) for k,v in report[tag].items()],flush=True)
    return report


if __name__=='__main__':
    Path(sys.argv[2]).write_text(json.dumps(evaluate(Path(sys.argv[1])),indent=2,allow_nan=False)+'\n')

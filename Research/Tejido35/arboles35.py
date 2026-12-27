"""Bosque de clasificación en matrices numéricas con dos clases."""
import numpy as np


def store(model,file):
    if list(model.classes_)!=[0,1]:
        raise ValueError('Clases inesperadas')
    # Formato numérico reproducible. No cargar objetos serializados de Python.
    packed={}
    for i,tree in enumerate(model.estimators_):
        a=tree.tree_
        packed[str(i)]=np.column_stack([a.feature,a.threshold,a.children_left,a.children_right,
                                        a.value[:,0,1]/a.value[:,0].sum(1)])
    np.savez_compressed(file,**packed)


def predict(z,file):
    scores=[]
    with np.load(file) as f:
        for k in f.files:
            a=f[k]
            ix=np.zeros(len(z),int)
            while True:
                q=a[ix]
                valid=q[:,2]>=0
                if not valid.any():
                    break
                v=q[valid]
                yes=z[valid,v[:,0].astype(int)]<=v[:,1]
                ix[valid]=np.where(yes,v[:,2],v[:,3]).astype(int)
            scores.append(a[ix,4])
    return np.mean(scores,0)

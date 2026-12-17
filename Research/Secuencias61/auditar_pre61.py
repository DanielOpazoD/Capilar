"""Inspección exclusiva de desarrollo, para saber si transfiere un preentrenamiento."""
from lectura61 import *
import os
def main(root,n):
    f=list((root/'gpu').glob(n+'?-0.npz'))
    assert len(f)==3
    torch.set_num_threads(2)
    group=root/'entrena0'
    z=np.load(group.with_suffix('.npz'))
    r=json.loads(group.with_suffix('.json').read_text())
    X=z['x']
    p=raw(X,f,'mps' if torch.backends.mps.is_available() else 'cpu')
    d=summary(p)
    guard=optical(X,z['q'],z['rest'],z['support'])
    ys=np.array([r[j]['T'] or -1 for j in z['index']])
    kinds=np.array([r[j]['kind'] for j in z['index']])
    slow=ys>=6
    print('Desarrollo, solo orientación. Mediana de puntuación y percentiles 90 y 100.')
    for name,q in [('lento',slow),('corto',(ys>0)&(ys<6))]+[(k,kinds==k) for k in ('parcial','detenido','nulo','activo')]:
        print(name,q.sum(),guard['ok'][q].sum(),np.round(np.percentile(d['score'][q],[50,90,100]),3),
          np.round(np.percentile(d['event'][q],[50,90]),3),np.round(np.median(d['estimate'][q]),2),
          int((abs(ys[q]-d['estimate'][q])<.5).sum()))
    np.save(root/f'pronostico-{n}.npy',p)
if __name__=='__main__':
    import sys
    main(Path(sys.argv[1]),sys.argv[2])

"""Trabajador CPU de Capilar. Solo matrices sintéticas y parámetros numéricos."""
import os
for k in ('OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','OMP_NUM_THREADS','VECLIB_MAXIMUM_THREADS'):
    os.environ[k]='1'
import time,json,sys
from pathlib import Path
from hashlib import sha256
import numpy as np

HERE=Path(__file__).resolve().parent
CASES={'red_completa':(), 'malla_comun':(), 'sin_gradientes':(20,21),
       'sin_apoyo':(22,23), 'sin_espacio':(9,10,11,12,13,16,17),
       'sin_falange_explicita':(18,19),'sin_tiempo_explicito':(0,1,24,25,26),
       'sin_contexto':(), 'sin_rama_temporal':(), 'orden_inverso':()}
AXIS=np.linspace(-3.,3.,41,dtype='f')

def forward(x,ctx,p,case):
    def linear(u,name,activation=True):
        v=u@p[name+'.weight'].T+p[name+'.bias']
        return v/(1.+np.exp(np.clip(-v,-70.,70.))) if activation else v
    a=((x-p['xm'])/p['xs']).clip(-5.,5.).astype('f')
    b=((ctx-p['bm'])/p['bs']).clip(-5.,5.).astype('f')
    if CASES[case]:
        a[:,:,CASES[case]]=0.
    elif case=='orden_inverso':
        a[:,:,2:24]=a[:,::-1,2:24].copy()
    u=linear(linear(a,'point.0'),'point.2').transpose(0,2,1)
    z=linear(linear(u,'temporal.0').reshape(len(a),-1),'temporal.3')
    c=linear(linear(b,'context.0'),'context.3')
    if case=='sin_contexto':
        c.fill(0.)
    if case=='sin_rama_temporal':
        z.fill(0.)
    raw=linear(linear(np.c_[z,c],'decision.0'),'decision.3',False)
    exp=np.exp(raw[:,:41]-raw[:,:41].max(1,keepdims=True))
    return np.c_[exp/exp.sum(1,keepdims=True),1./(1.+np.exp(-raw[:,-1].clip(-70.,70.)))]

def median(prob,clock):
    dist=prob[:,:41]
    cdf=dist.cumsum(1)
    k=(cdf<.5).sum(1).clip(0,40)
    j=np.arange(len(dist))
    return clock+AXIS[k]+.15*((.5-cdf[j,k])/dist[j,k].clip(1.e-5)+.5)

def calculate(i,folder):
    start=time.perf_counter()
    manifest=json.loads((folder/'manifest.json').read_text())
    def safe(name):
        h=manifest['files'][name]
        path=folder/name
        if sha256(path.read_bytes()).hexdigest()!=h:
            raise ValueError('No coincide el resumen de '+name)
        with np.load(path,allow_pickle=False) as f:
            return dict(f)
    a=safe('datos-%d.npz'%i)
    p=safe('red-%d.npz'%i)
    cpu=time.perf_counter()
    result={}
    # Las etiquetas solo se consultan tras el cálculo de las distribuciones.
    for name in CASES:
        x=a['b' if name=='malla_comun' else 'a']
        pred=np.concatenate([forward(x[s:s+128],a['f'][s:s+128],p,name) for s in range(0,len(x),128)])
        seconds=median(pred,a['base'])
        good=(a['event']==1)&(a['prior']==1)
        err=abs(seconds[good]-a['t90'][good])
        z=dict(ok=int(good.sum()),hits=int((err<.5).sum()),ae=float(err.sum()),
               brier=float(((pred[:,-1]-a['event'])**2).sum()))
        if name in ('red_completa','malla_comun'):
            target=a['ref_a' if name=='red_completa' else 'ref_b']
            z['diff']=float(np.max(abs(pred-target)))
            if z['diff']>2.e-5:
                raise RuntimeError('La ejecución portátil no reproduce la salida de PyTorch.')
        result[name]=z
    return dict(fold=i,rows=len(a['a']),groups=manifest['hands'][i],ref=manifest['id'],
        metrics=result,seconds=time.perf_counter()-start,kernel=time.perf_counter()-cpu)

if __name__=='__main__':
    count=int(os.getenv('CLOUD_RUN_TASK_COUNT','5'))
    i=int(os.environ.get('CLOUD_RUN_TASK_INDEX',sys.argv[1] if len(sys.argv)>1 else '-1'))
    if count!=5 or not 0<=i<count:
        raise ValueError('Se requieren cinco tareas numeradas de 0 a 4.')
    summary=calculate(i,HERE)
    print(json.dumps(dict(c60=summary),allow_nan=False,separators=(',',':')),flush=True)

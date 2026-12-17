"""Falsación en desarrollo. No usar la salida de estos ensayos para seleccionar el lector."""
import numpy as np
from banco59 import ROOT,HERE,save,pool_init
from historico59 import observations
from huella58 import optics,deplane,projection
from medir59 import measure

def levels(a,b,r,u):
    c,red,_,_ = optics(a)
    weights = 1./(1.+(np.ptp(red[:,-8:],1,keepdims=True)/5.)**2)
    v = deplane(c,red,weights)
    first = projection(v,v[:,:4].mean(1,keepdims=True),weights)
    take = [measure(a[i:i+64],b[i:i+64],r[i:i+64],u[i:i+64],fold='57') for i in range(0,len(a),64)]
    tr = np.array([x['trail'] for p in take for x in p])
    z = np.stack([first,tr[:,:,1],tr[:,:,2]],2)
    return z[:,-7:].mean(1)/np.maximum(.001,z[:,:4].mean(1))

def regression(x,y):
    b,a = np.polyfit(np.repeat(x,len(y[0])),y.ravel(),1)
    order = np.mean(y[2]>y[1])
    return dict(intercepto=a,pendiente=b,orden=order,medianas=np.median(y,1).tolist(),
               pasa=bool(.90<=b<=1.10 and abs(a)<=.02 and order>=.95))

def experiment(x,y,g):
    # Una mano por pareja, el RGB de otra como patrón. Base emparejada incluso en ruido.
    rng = np.random.default_rng(59002)
    idx = np.where((g[:,2]>0)&(g[:,4]==0)&(g[:,1]<5.)&(g[:,5]==0))[0]
    _,pos = np.unique(g[idx,0],return_index=True)
    idx = idx[pos]
    rng.shuffle(idx)
    idx = idx[:min(len(idx)//3*3,300)]
    a,b,r,u = [x[k][idx] for k in 'abru']
    early = np.mean(a[:,:3].astype(float),1)
    tail = np.mean(a[:,-7:].astype(float),1)
    diff = 100.*np.log(np.maximum(early,100.)/np.maximum(tail,100.))
    rel = diff[:,:25]-np.median(diff[:,50:],1,keepdims=True)
    amp = np.sum(rel*y[idx,:,None],1)/np.maximum(.001,np.sum(y[idx]**2,1)[:,None])
    chrom = amp[:,2]+.45*amp[:,1]-1.45*amp[:,0]
    signature = np.median(amp[chrom>1.],0)
    signature /= signature[2]+.45*signature[1]-1.45*signature[0]
    energy = np.percentile(chrom[chrom>1.],[100./6,50.,500./6])
    strengths = np.repeat(energy,len(a)//3)
    base = a[np.arange(len(a))[:,None],rng.integers(39,46,(len(a),46))]
    donor = np.roll(idx,1)
    assert np.all(g[donor,0]!=g[idx,0])
    field = strengths[:,None,None]*y[donor,:,None]*signature
    rho = np.array([0.,.05,.15,1.])
    res = []
    for v in rho:
        k = np.where(np.arange(46)<20,1.,v)
        sample = base.copy()
        change = np.exp(.01*field[:,None]*k[None,:,None,None])
        sample[:,:,:25] = np.rint(base[:,:,:25]*change).clip(0.,65535.).astype('uint16')
        res.append(levels(sample,b,r,u))
    z = np.array(res)
    out = dict(amplitudes=energy.tolist(),firma=signature.tolist(),manos=len(a),niveles=rho.tolist())
    for j,n in enumerate(['plantilla58','huella59','global59']):
        out[n] = [regression(rho,col) for col in np.split(z[:,:,j],3,axis=1)]
    return out

def hidden(x,g):
    # Mismo final de la visita, se ocultan muestras al inicio y se remuestrea
    # la parte disponible conservando los tiempos desde la retirada.
    idx = np.where((g[:,2]>0)&(g[:,1]<6.))[0][:512]
    a,b,r,u = [x[k][idx] for k in 'abru']
    out = {}
    for delay in (0.,.2,.4,.6):
        pos = np.linspace(45*delay/(b[:,-1,0]-b[:,0,0]),np.full(len(b),45.),46).T
        j = pos.astype(int).clip(0,44)
        def remap(data):
            vals = data[np.arange(len(a))[:,None],j]
            right = data[np.arange(len(a))[:,None],j+1]
            w = (pos-j).reshape(j.shape+(1,)*(data.ndim-2))
            return vals*(1.-w)+right*w
        rgb,aux = np.rint(remap(a)).astype('uint16'),remap(b).astype('f')
        outp = []
        for i in range(0,len(b),64):
            sl = slice(i,i+64)
            outp.extend(measure(rgb[sl],aux[sl],r[sl],u[sl],fold='57'))
        t = np.array([v['post'][0] for v in outp])
        if delay==0.:
            ref = t.copy()
        out[str(delay)] = dict(n=len(t),sesgo=np.mean(t-ref),cambio=np.mean(abs(t-ref)),
            mae=np.mean(abs(t-g[idx,1])),fraccion_mayor_02=np.mean(abs(t-ref)>.2))
    return out

if __name__=='__main__':
    pool_init()
    x = observations('57')
    with np.load(ROOT/'verdad-57.npz') as z:
        y,g = z['y'],z['g']
        assert np.array_equal(z['keys'],x['keys'])
    out = dict(escalon=experiment(x,y,g),inicio=hidden(x,g))
    save(HERE/'datos/Controles.json',out)
    print(out['inicio'])

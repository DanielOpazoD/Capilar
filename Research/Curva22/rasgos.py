"""Descriptores de forma, respuesta cromática y contraste. Sin nombres ni referencias del banco."""
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor
import os,sys
import numpy as np
from scipy.ndimage import gaussian_filter1d,median_filter
from scipy.optimize import isotonic_regression

def cross(t,y):
    # Proyección monótona de la serie sobre la que se interpola la primera llegada.
    levels=np.array([.96,.90,.80,.70,.60,.5,.4,.3,.25,.20,.17,.15,.125,.10,.08,.06,.04,.02])
    fit=isotonic_regression(y,increasing=False).x
    j=np.clip(np.searchsorted(-fit,-levels),1,len(t)-1)
    return t[j-1]+(t[j]-t[j-1])*np.clip((fit[j-1]-levels)/np.maximum(1e-8,fit[j-1]-fit[j]),0,1)

def features(z):
    if 'c' not in z:return None
    t=z['t']; q=z['q']
    geom=z['geometry'];r,hold,second,n,fps=geom[:5]
    if len(t)<14 or not np.any(q>.94):return None
    j=np.argmax(q>.94)
    j=max(j,1)
    if t[j]>.95 or t[-1]-t[j]<1 or len(t)-j<10:return None
    raw=z['c'].astype(float)
    b0=raw[-max(4,int(1.2/np.median(np.diff(t[-10:])))):]
    base=np.median(b0,axis=0)
    # Promediar cinco ventanas del pulpejo; la más distal del eje del dedo controla la iluminación.
    a=raw[j:]-base
    times=t[j:]
    h=np.mean(a[:2,:5],axis=0)
    x={}
    x.update(oculta=t[j],contacto=hold,vecino=second/max(hold,1),correlacion=np.quantile(q[j:],.05),
             espera=t[np.argmax(q>.8)],desplazamiento=np.hypot(np.ptp(z['u'][j:]),np.ptp(z['v'][j:]))/r)
    amp=h.mean(axis=0)
    x.update(azul=amp[0]/max(1,amp[1]),rojo=amp[2]/max(1,amp[1]),ganancia=amp[1],
             desigual=np.ptp(h[:,1])/max(1,amp[1]),debil=np.min(h[:,1])/max(1,amp[1]))
    k=a[:,:5].mean(axis=1)
    ref=a[:,6]
    x['fuera']=np.max(np.abs(np.mean(ref[:3],axis=0)))/max(1,amp[1])
    x['ruido']=np.mean(np.std(b0[:,:5],axis=0))/max(1,amp[1])
    x['igual']=np.mean(np.max(np.abs(np.diff(k,axis=0)),axis=1)<.01)
    x['distal']=np.mean(a[:2,5,1])/max(1,amp[1])
    x['final']=np.median(k[times>=times[-1]-1.8,1])/max(1,amp[1])
    x['cambio_final']=np.median(k[(times>=times[-1]-2.5)&(times<=times[-1]-.5),1])/max(1,amp[1])
    # El verde, el contraste cromático y la referencia vecina tienen sesgos distintos.
    signals={'g':k[:,1],'op':k[:,1]-.6*k[:,2],'bg':k[:,1]+.45*k[:,0],
             'local':k[:,1]-.65*ref[:,1],'ratio':k[:,1]-k[:,2]*(base[:5,1].mean()/max(1,base[:5,2].mean()))}
    zones=a[:,:5,1]
    tc=[]
    for signal in zones.T:
        tc.append(cross(times,signal/max(1,signal[:2].mean())))
    tc=np.asarray(tc)
    for i in [5,9,13,15]:
        x['zonas'+str(i)]=np.median(tc[:,i])
        x['rango'+str(i)]=np.ptp(tc[:,i])
        x['mad'+str(i)]=np.median(abs(tc[:,i]-np.median(tc[:,i])))
    for name,signal in signals.items():
        y=signal/max(1,signal[:2].mean())
        c=cross(times,y)
        for i,u in enumerate(c):x[name+str(i)]=u
        mid=c[13]
        for i in [2,5,9,11,14,16]:
            x[name+'dt'+str(i)]=c[i]-mid
            x[name+'p'+str(i)]=c[i]/max(.05,mid)
        fit=isotonic_regression(y,increasing=False).x
        x[name+'rms']=np.mean((y-fit)**2)**.5
        x[name+'plateau']=np.mean(fit[:3])
        x[name+'ruido']=np.std(y[-10:])
        if name in ('g','op'):
            for i,p in enumerate([.10,.2,.3,.4,.5,.6,.7,.8,.9,1.,1.1,1.25,1.5]):
                x[name+'pos'+str(i)]=np.interp(p*mid,times,fit)
            for i,u in enumerate([.1,.25,.5,.75,1.,1.5,2,3,4,5,6,7,8,9,10,11,12]):
                x[name+'m'+str(i)]=np.interp(times[0]+u,times,fit)
    # Giro del vector RGB respecto al sentido de retorno medido al principio.
    unit=amp/max(1,np.linalg.norm(amp))
    for label,ix in [('temprano',times<=times[0]+.6),('medio',times<max(times[0]+.6,x['g13'])),('todo',times>0)]:
        p=k[ix]
        x[label+'ort']=np.mean(np.linalg.norm(p-np.outer(p@unit,unit),axis=1))/max(1,np.linalg.norm(amp))
        x[label+'rojo']=np.sum(p[:,1]*p[:,2])/max(1,np.sum(p[:,1]**2))
        x[label+'azul']=np.sum(p[:,1]*p[:,0])/max(1,np.sum(p[:,1]**2))
    from formas import shape
    shape(times,[signals['g'],signals['op'],signals['local']],x)
    if not np.isfinite(list(x.values())).all():return None
    return x

def calc(p):
    a=dict(np.load(p))
    v=features(a)
    if v is None:return None
    return v,[float(a['t'][-1]),float(a['onset']),*a['geometry'][[0,5,6]].tolist()]
def pack(src):
    files=sorted(src.glob('*.npz'))
    if not files:raise ValueError(src)
    with ProcessPoolExecutor(int(os.getenv('THREADS','5'))) as pool:
        out=list(pool.map(calc,files,chunksize=10))
    keys=list(next(r[0] for r in out if r))
    assert all(list(r[0])==keys for r in out if r)
    data=np.array([list(r[0].values()) if r else [0]*len(keys) for r in out])
    info=np.array([r[1] if r else [0]*5 for r in out])
    d=Path('data')/src.parent.name
    d.mkdir(exist_ok=True,parents=True)
    np.savez_compressed(d/src.name,x=data,info=info,keys=keys,ids=[f.stem for f in files])
    print(src,len(files),sum(r is not None for r in out),flush=True)
if __name__=='__main__':
    for src in map(Path,sys.argv[1:]):pack(src)

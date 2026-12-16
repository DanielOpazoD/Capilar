"""Contraste de familias de recuperación con amplitud libre y origen en la retirada."""
import numpy as np
from scipy.special import ndtr
from functools import lru_cache
grid=np.arange(.05,14.01,.1)
@lru_cache(1)
def bank():
    curves=[]
    for width in np.arange(.4,11.91,.10):
        u=grid/width
        for p in np.arange(.6,2.01,.08):
            curves.append((width,0,p,0,np.exp(-np.log(10)*u**p)))
            for beta in [1,1.8,3.5]:
                curves.append((width,1,p,beta,(1+(10**(1/beta)-1)*u**p)**(-beta)))
        for s in np.arange(.36,1.19,.045):
            curves.append((width,2,s,0,ndtr(-np.log(u)/s-1.281551565545)))
        for weight in [.09,.15,.21,.28]:
            for ratio in [3,5,8]:
                a,b=1.,12.
                for _ in range(20):
                    m=(a+b)*.5
                    if (1-weight)*np.exp(-m)+weight*np.exp(-m/ratio)>.10:a=m
                    else:b=m
                curves.append((width,3,weight,ratio,(1-weight)*np.exp(-u*m)+weight*np.exp(-u*m/ratio)))
    params=np.array([c[:4] for c in curves])
    B=np.ascontiguousarray(np.stack([c[4] for c in curves]),dtype='f')
    return params,B,np.cumsum(B,axis=1),np.cumsum(B**2,axis=1)

def shape(times,signals,x):
    params,B,S,Q=bank()
    start=min(12,np.searchsorted(grid,times[0]))
    end=min(len(grid)-1,max(start+4,np.searchsorted(grid,times[-1])-1))
    length=end-start+1
    ys=np.zeros((len(grid),3),dtype='f')
    for k,y in enumerate(signals):
        ys[start:end+1,k]=np.interp(grid[start:end+1],times,y/max(1,y[:2].mean()))
    inner=B@ys
    def sum_masked(p):return (p[:,end]-(p[:,start-1] if start else 0)).astype(float)[:,None]
    u=sum_masked(S);v=sum_masked(Q)
    yy=np.sum(ys**2,axis=0,dtype=float)
    ysum=np.sum(ys,axis=0,dtype=float)
    # Ajuste con penalización suave del desplazamiento final.
    divisor=length+20
    scale=np.clip((inner-u*ysum/divisor)/np.maximum(v-u*u/divisor,1e-8),.6,3.0)
    offset=(ysum-u*scale)/divisor
    rss=yy-2*inner*scale+v*scale**2-divisor*offset**2
    rms=np.sqrt(np.maximum(0,rss)/length)
    # Evitar extrapolaciones de palidez extrema con poca información en el inicio.
    loss=rms+.004*np.abs(np.log(scale))
    for k in range(3):
        j=np.argmin(loss[:,k])
        prefix='forma'+str(k)+'_'
        x[prefix+'tiempo'],x[prefix+'tipo'],x[prefix+'p'],x[prefix+'q']=params[j]
        x[prefix+'rms']=rms[j,k]
        x[prefix+'pico']=scale[j,k]
        x[prefix+'offset']=offset[j,k]
        plausible=params[loss[:,k]<=loss[j,k]+.002,0]
        x[prefix+'bajo']=min(plausible)
        x[prefix+'alto']=max(plausible)
        x[prefix+'amplitud']=np.ptp(plausible)
        for h in range(4):
            a=np.where(params[:,1]==h)[0]
            z=a[np.argmin(loss[a,k])]
            x[prefix+'T'+str(h)]=params[z,0]
            x[prefix+'E'+str(h)]=loss[z,k]-loss[j,k]
        x[prefix+'delta']=params[j,0]-x['g13']

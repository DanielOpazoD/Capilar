"""Campo óptico del pulpejo en coordenadas de la falange. No atribuye una causa clínica."""
import numpy as np
from extraer import traces,tips,track,cv
from leer import sample
from rasgos import cross

def spatial(im,u,v,r):
    # Nueve regiones de igual tamaño, desplazadas con la punta.
    xx,yy=np.meshgrid([-.38,0,.38],[-.25,.13,.51])
    dx,dy=np.meshgrid(np.linspace(-.14,.14,5),np.linspace(-.14,.14,5))
    sx=r*(xx.reshape(1,9,1)+dx.reshape(1,1,25))
    sy=r*(yy.reshape(1,9,1)+dy.reshape(1,1,25))
    out=[]
    for i in range(0,len(im),120):
        batch=im[i:i+120]
        n=len(batch)
        mx=np.clip(u[i:i+n,None,None]+sx,0,89)
        my=np.clip(v[i:i+n,None,None]+sy,0,159)+160*np.arange(n)[:,None,None]
        a=cv.remap(batch.reshape(-1,90,3),mx.reshape(n,-1).astype('f'),
                   my.reshape(n,-1).astype('f'),cv.INTER_LINEAR,borderMode=cv.BORDER_REPLICATE)
        out.append(a.reshape(n,9,25,3).mean(axis=2))
    return np.concatenate(out)

def contact_order(t,im,start,candidates):
    # La oclusión rompe el contorno de la falange. Evaluar el cambio rápido
    # a ambos lados y debajo de la punta antes de medir el cambio de tono.
    if len(candidates)<2:return candidates
    a=max(0,start-2)
    b=np.searchsorted(t,t[start]+.60)
    frames=im[a:b].astype('f')
    change=np.max(np.abs(np.diff(frames,axis=0)),axis=0)
    energy=np.maximum(0,np.max(change,axis=2)-10)
    yy,xx=np.indices(energy.shape)
    def contact(tip):
        x,y,r=tip
        u,v=(xx-x)/r,(yy-y)/r
        left=(u>=-1.8)&(u<0)&(abs(v)<.77)
        right=(u>0)&(u<=1.8)&(abs(v)<.77)
        core=(abs(u)<.62)&(abs(v)<.64)
        return max(np.mean(energy[left]),np.mean(energy[right]))+.75*np.mean(energy[core])
    return sorted(candidates,key=contact,reverse=True)

def describe(path,contact=True):
    t,im,seed,fps=sample(path)
    z=traces(t,im,seed,fps,contact=contact_order if contact else None)
    if not z:return None
    # Conservar las hipótesis de movimiento. Una ráfaga no demuestra el cese de presión.
    burst=float(t[seed])
    early=float(z['onset'])
    section=np.where((t>=min(early,burst)) & (t<=max(early,burst)+.6))[0]
    steps=section[section>0]
    if not len(steps):return None
    differences=np.max(abs(im[steps].astype('f')-im[steps-1]),axis=3)
    peak=float(t[steps[np.argmax(np.mean(np.maximum(differences-12,0),axis=(1,2)))]])
    r,_,_,_,_,x,y=z['geometry']
    t=z['t'];im=im[-len(t):]
    # La señal empieza cuando el contorno vuelve a ser visible.
    ix=np.flatnonzero(z['q']>.94)
    if not len(ix) or ix[0]>=len(t)-8:return None
    j=max(1,int(ix[0]))
    roi=spatial(im,z['u'],z['v'],r)[j:]
    t=t[j:]
    distal=z['c'][j:,6].astype(float)
    tail=t>=t[-1]-1.3
    def baseline(a):return np.median(a[tail],axis=0)
    # Cambio de iluminación multiplicativo por canal en una zona del mismo dedo.
    # La corrección se conserva junto a los datos sin corregir para comprobar sesgo.
    light=np.log(np.maximum(1,distal)/np.maximum(1,baseline(distal)))
    corrected=roi*np.exp(-light[:,None,:])
    delta=corrected-baseline(corrected)
    green=delta[:,:,1]
    amplitudes=np.median(green[:2],axis=0)
    pooled=np.mean(green,axis=1)
    power=float(np.mean(amplitudes))
    raw=roi[:,:,1].mean(axis=1)
    raw=raw-baseline(raw)
    color=np.mean(delta[:2],axis=(0,1))
    # Distancia de la dirección del contraste al eje acromático.
    chromatic=float(np.linalg.norm(color-np.mean(color))/max(1,np.linalg.norm(color)))
    arrival=np.array([cross(t,s/max(1,s[:2].mean()))[5] if s[:2].mean()>=3 else np.nan for s in green.T])
    grid=arrival.reshape(3,3)
    pair=grid[:,2]-grid[:,0]
    delay=float(np.nanmedian(pair)) if np.isfinite(pair).sum()>=2 else None
    late=t>=max(2.5,t[-1]*.4)
    pathxy=np.stack([z['u'][j:],z['v'][j:]],axis=1)
    motion=float(np.linalg.norm(np.std(pathxy[late],axis=0))/r) if late.sum()>=3 else None
    # El vecino es un testigo separado. Su color nunca sustituye al del dedo elegido.
    other=[]; neighbor=[]
    for a,b,c in tips(im[-1]):
        if abs(a-x)<r:continue
        col,quality,_,_=track(im,a,b,c)
        col=col[j:]
        ref=col[:,6]
        independent=col[:,:5,1].mean(axis=1)*baseline(ref)[1]/np.maximum(1,ref[:,1])
        valid=np.flatnonzero((quality[j:]>.94)&(t<2))
        if len(valid)<2:continue
        val=independent-baseline(independent)
        other.append(float(np.median(val[valid[:3]])))
        neighbor.append(val)
    adjacent=max(other,default=None)
    def arrival90(values):
        amp=np.mean(values[:2])
        return float(cross(t,values/amp)[13]) if amp>=3 else None
    return dict(onset=early,burst=burst,peak=peak,onset_difference=abs(burst-early),x=float(x),y=float(y),r=float(r),visible=float(t[0]),
        movement=motion,light=float(np.linalg.norm(np.std(light[late],axis=0))) if late.sum()>=3 else None,
        neighbor=adjacent,amplitude=power,chroma=chromatic,delay=delay,
        raw90=arrival90(raw),corrected90=arrival90(pooled),
        field=[float(a) if np.isfinite(a) else None for a in arrival],
        trajectory=pathxy[::3].round(3).tolist(),times=t[::3].round(4).tolist(),
        common=(100*light[:,1])[::3].round(3).tolist(),local=pooled[::3].round(3).tolist(),
        before=raw[::3].round(3).tolist(),neighbor_signal=neighbor[int(np.argmax(other))][::3].round(3).tolist() if other else [],
        cause='indeterminada')

if __name__=='__main__':
    import argparse,json
    from pathlib import Path
    parser=argparse.ArgumentParser(description="Describir un campo óptico experimental sin emitir una lectura clínica.")
    parser.add_argument('video',type=Path)
    parser.add_argument('salida',type=Path)
    args=parser.parse_args()
    obs=describe(args.video)
    if obs is None:
        obs=dict(cause='indeterminada',estado='No se reconoció una región estable.')
    elif obs['times'][-1]<10:
        obs.update(raw90=None,corrected90=None,estado='Observación inferior a diez segundos. Cruces omitidos.')
    else:
        obs['estado']='Solo descripción del color. La causa no se identifica por RGB.'
    payload=json.dumps(obs,indent=2,allow_nan=False,ensure_ascii=False)
    with args.salida.open('x') as out:
        out.write(payload+'\n')
    print(obs['estado'])

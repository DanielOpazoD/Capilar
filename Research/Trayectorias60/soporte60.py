"""Estimar traslación, giro y escala con el contorno antes del desplazamiento residual."""
import numpy as np
import cv2 as cv

from zonas60 import follow as independent

def geometry(frames,prior,radius,ref):
    red = np.ascontiguousarray(frames[:,:,:,2],dtype='f')
    # Suprimir fondos lisos y atenuar el cambio del color dentro del dedo.
    ims = np.stack([cv.GaussianBlur(f,(0,0),.86)-cv.GaussianBlur(f,(0,0),3.1) for f in red])
    im = ims[ref]
    dy,dx = np.gradient(im)
    y,x = np.indices(im.shape,dtype='f')
    center = prior[ref,12]
    rel = np.hypot(x-center[0],y-center[1])/radius
    mag = np.hypot(dx,dy)
    ok = (x>3)&(x<86)&(y>3)&(y<156)&(rel<2.4)&(mag>1.15)
    if ok.sum()<36:
        return np.zeros_like(prior),np.zeros(len(ims))
    take = np.where(ok.ravel())[0]
    if len(take)>480:
        keep = np.argpartition(mag.ravel()[take],-480)[-480:]
        take = take[keep]
    px,py,gx,gy,val = (a.ravel()[take] for a in [x,y,dx,dy,im])
    ux,uy = (px-center[0])/radius,(py-center[1])/radius
    mat = np.stack([gx,gy,ux*gx+uy*gy,ux*gy-uy*gx,val*.25],axis=1).astype('f')
    m = len(ims)
    base = prior[:,12]-center
    originx = (px[None]+base[:,0,None]).astype('f')
    originy = (py[None]+base[:,1,None]).astype('f')
    delta = np.zeros((m,5),'f')
    def move(v,u):
        a,b,c,d,k = (col[:,None] for col in delta.T)
        return a+c*v-d*u,b+c*u+d*v
    ridge = np.diag([24.,24.,35.,35.,48.]).astype('f')
    anchor = ims.reshape(-1,90)
    rows = 160.*np.arange(m,dtype='f')[:,None]
    for iteration in range(6):
        a,b = move(ux,uy)
        mx,my = originx+a,originy+b
        obs = cv.remap(anchor,mx.astype('f'),(my.clip(0.,159.)+rows).astype('f'),cv.INTER_LINEAR)
        err = (val[None]*(1.+.25*delta[:,4,None])-obs)
        valid = (mx>1)&(mx<88)&(my>1)&(my<158)
        weight = valid/(1.+np.square(err/(6. if iteration<2 else 2.6)))
        weighted = weight[:,None,:]*mat.T[None]
        step = np.linalg.solve(weighted@mat+ridge,weighted@err[:,:,None])[:,:,0]
        # El parámetro de contraste compensa ganancia, con signo opuesto.
        delta[:,:4] += step[:,:4].clip(-1.4,1.4)
        delta[:,4] = np.clip(delta[:,4]-step[:,4],-1.,1.)
    delta[:,:2] = delta[:,:2].clip(-4.,4.)
    delta[:,2:4] = delta[:,2:4].clip(-2.25,2.25)
    a,b = move(*((prior[ref]-center)/radius).T)
    confidence = np.clip((weight.mean(1)-.24)/.52,0.,1.)
    return np.stack([a,b],2)*confidence[:,None,None],confidence

def combine(common,quality,local,q):
    # Un punto aislado no prueba deformación. Buscar otros desplazamientos
    # locales coherentes en su vecindad, sin reemplazar su trayectoria por la media.
    gap = local-common
    k = np.indices((5,5)).reshape(2,25)
    adj = ((k[:,:,None]-k[:,None])**2).sum(0)
    adj = ((adj>0)&(adj<=2)).astype('f')
    good = np.clip((q-.30)/.37,0.,1.)
    count = adj@good[:,:,None]
    nearby = (adj@(gap*good[:,:,None]))/count.clip(.1)
    agree = np.clip((nearby*gap).sum(2)/1.4,0.,1.)*np.minimum(1.,count[:,:,0]/1.8)
    weight = good*(.14+.82*np.maximum(agree,1.-quality[:,None]))
    shift = common+weight[:,:,None]*gap
    # Si ni el contorno ni la textura son fiables, se conserva la malla
    # inicial. El apoyo de la geometría por sí solo no llega a confianza alta.
    confidence = .78*q+.22*quality[:,None]
    shift[confidence<=.14] = 0.
    return shift.astype('f'),confidence.astype('f')

def follow(frames,prior,radius,ref):
    a,b = geometry(frames,prior,radius,ref)
    u,v = independent(frames,prior,radius,ref)
    return combine(a,b,u,v)

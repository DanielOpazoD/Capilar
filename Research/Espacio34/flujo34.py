"""Flujo óptico directo e inverso entre el último cuadro y los huecos del seguimiento."""
import cv2 as cv
import numpy as np


def corroborate(im,tip,z,prev):
    x,y,r=tip
    yy,xx=np.indices(im.shape[1:3])
    mask=(((xx-x)/r)**2+((yy-y)/r)**2<1.51**2)&(((xx-x)/r)**2+((yy-y)/r)**2>.50**2)
    mask &= (yy-y)<1.31*r
    ok=np.zeros(len(im),bool)
    final=cv.cvtColor(im[-1],cv.COLOR_BGR2GRAY)
    pts=cv.goodFeaturesToTrack(final,44,.002,max(2.,.16*r),mask=mask.astype('uint8'),blockSize=3)
    if pts is None or len(pts)<5:
        return ok
    settings=dict(winSize=(11,11),maxLevel=1,criteria=(cv.TERM_CRITERIA_EPS|cv.TERM_CRITERIA_COUNT,15,.02))
    for i in np.flatnonzero((z['q']>.78)&(~prev)&(z['t']>=.37)):
        curr=cv.cvtColor(im[i],cv.COLOR_BGR2GRAY)
        nxt,s1,e=cv.calcOpticalFlowPyrLK(final,curr,pts,None,**settings)
        back,s2,_=cv.calcOpticalFlowPyrLK(curr,final,nxt,None,**settings)
        dx=(nxt-pts)[:,0]
        good=(s1[:,0]>0)&(s2[:,0]>0)&(e[:,0]<10.)&(np.linalg.norm((back-pts)[:,0],axis=1)<.55)
        if good.sum()<5:
            continue
        vector=np.median(dx[good],axis=0)
        hits=good&(np.linalg.norm(dx-vector,axis=1)<.85)
        if hits.sum()<max(5,.30*len(pts)) or np.linalg.norm(np.ptp(pts[hits,0],axis=0))<r:
            continue
        d=[z['u'][i]-x,z['v'][i]-y]
        ok[i]=np.linalg.norm(vector-d)<1.25
    return ok


def widen(im,tip,z):
    """Corregir solo cuadros de correlación insuficiente con otra búsqueda sobre la misma plantilla."""
    x,y,r=tip
    x0,x1=max(0,x-round(1.28*r)),min(90,x+round(1.28*r)+1)
    y0,y1=max(0,y-round(1.25*r)),min(160,y+round(1.42*r)+1)
    margin=round(min(1.20*r,15.))
    left,top=max(0,x0-margin),max(0,y0-margin)
    right,bottom=min(90,x1+margin),min(160,y1+margin)
    pattern=im[-1,y0:y1,x0:x1,2].copy()
    def offset(values,k):
        if k==0 or k>=len(values)-1:
            return 0.
        a,b,c=values[k-1:k+2].astype(float)
        return .5*(a-c)/(a+c-2*b) if 2*b-a-c>1.e-6 else 0.
    for i in np.flatnonzero((z['q']<=.95)&(z['t']>=.32)):
        p=cv.matchTemplate(im[i,top:bottom,left:right,2],pattern,cv.TM_CCOEFF_NORMED)
        _,s,_,(u,v)=cv.minMaxLoc(p)
        if s>max(.945,z['q'][i]+.007):
            z['u'][i]=x+left+u-x0+offset(p[v],u)
            z['v'][i]=y+top+v-y0+offset(p[:,u],v)
            z['q'][i]=s

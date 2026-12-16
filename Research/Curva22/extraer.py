"""Localización palmar retrospectiva. La fase de desarrollo solo admite dedos hacia arriba."""
from leer import *
import math
from concurrent.futures import ProcessPoolExecutor

def tips(final):
    # Anatomía aproximada de la punta por distancia al contorno.
    im=cv.GaussianBlur(final,(3,3),0).astype('f')
    b,g,r=cv.split(im)
    bg=np.median(im[:8],axis=(0,1))
    mask=(r>np.maximum(50,bg[2]+18))&(r>b*1.18)&(r>g*1.06)
    dist=cv.distanceTransform(mask.astype('uint8'),cv.DIST_L2,5)
    # La primera sección ancha de cada falange da su radio aproximado.
    ys,xs=np.where((dist>=cv.dilate(dist,np.ones((3,9),'uint8'))-.1)&(dist>4.5))
    found=[]
    for y,x in zip(ys,xs):
        x,y=int(x),int(y)
        if y>100 or x<6 or x>83 or any(abs(x-u)<max(10,r*1.3) for u,_,r in found):continue
        radius=float(dist[y,x])
        if radius>25 or y<radius:continue
        if dist[min(y+int(radius*1.5),159),x]<radius*.4:continue
        if np.min(dist[max(0,y-round(radius*1.45)):y,x])>1:continue
        found.append((x,y,radius))
    return found

def onset(t,im,start):
    # Avanzar desde una época de contacto inmóvil hacia el movimiento de salida.
    a=max(0,start-int(.73/np.median(np.diff(t[max(0,start-7):start+3]))) )
    f=im[a:min(len(t),start+18),::2,::2].astype('int16')
    diff=np.max(np.abs(np.diff(f,axis=0)),axis=3)
    m=np.mean(np.maximum(0,diff-7),axis=(1,2))
    j=start-a
    if len(m)<2:return start
    active=np.where(m>max(.028,.014*max(m)))[0]+1
    if not len(active):return start
    k=np.argmin(abs(active-j))
    while k>0 and active[k]-active[k-1]<=2:k-=1
    return int(active[k]+a)

def track(im,x,y,r):
    x0,x1=max(0,x-round(1.28*r)),min(90,x+round(1.28*r)+1)
    y0,y1=max(0,y-round(1.25*r)),min(160,y+round(1.42*r)+1)
    m=round(.55*r)
    x2,x3=max(0,x0-m),min(90,x1+m)
    y2,y3=max(0,y0-m),min(160,y1+m)
    red=np.ascontiguousarray(im[:,y2:y3,x2:x3,2])
    base=red[-1,y0-y2:y1-y2,x0-x2:x1-x2]
    def sub(v,a):
        if not 0<a<len(v)-1:return 0
        l,c,h=map(float,v[a-1:a+2])
        return (.5*(l-h)/(l+h-2*c)) if 2*c-l-h>1e-6 else 0
    xx=[];yy=[];qs=[]
    for img in red:
        grid=cv.matchTemplate(img,base,cv.TM_CCOEFF_NORMED)
        _,q,_,(u,v)=cv.minMaxLoc(grid)
        xx.append(x+x2-x0+u+sub(grid[v],u))
        yy.append(y+y2-y0+v+sub(grid[:,u],v))
        qs.append(q)
    xx=np.array(xx,dtype='f')[:,None]; yy=np.array(yy,dtype='f')[:,None]
    # Promedios locales interpolados, sin igualar la intensidad de cada cuadrante.
    dx=np.array([0,-.22,.22,-.22,.22,0,0],dtype='f')
    dy=np.array([.13,-.10,-.10,.36,.36,.88,1.88],dtype='f')
    offsets=np.arange(-.24,.25,.12,dtype='f')
    ox,oy=np.meshgrid(offsets,offsets)
    mx=(xx[:,:,None]+r*(dx[:,None]+ox.ravel())).reshape(len(im),-1)
    my=(yy[:,:,None]+r*(dy[:,None]+oy.ravel())).reshape(len(im),-1)
    my=np.clip(my,0,158.9)+np.arange(len(im),dtype='f')[:,None]*160
    colors=cv.remap(im.reshape(-1,90,3),mx,np.clip(my,0,None),cv.INTER_LINEAR,borderMode=cv.BORDER_REPLICATE) if len(im)<204 else np.concatenate([
        cv.remap(im[k:k+150].reshape(-1,90,3),mx[k:k+150],my[k:k+150]-k*160,cv.INTER_LINEAR,borderMode=cv.BORDER_REPLICATE) for k in range(0,len(im),150)])
    return colors.reshape(len(im),7,-1,3).mean(axis=2,dtype='f'),np.asarray(qs),xx[:,0],yy[:,0]

def traces(t,im,start,fps,contact=None,*,anchor=None):
    start=onset(t,im,start)
    if start<1 or start>=len(t)-3:return None
    pre=im[max(0,start-3):start].mean(axis=0)
    final=im[-1]
    candidates=tips(final) if anchor is None else [anchor]
    if not candidates:return None
    def coverage(p):
        x,y,r=p;d=max(3,int(r*.65))
        a=np.s_[max(0,y-d):y+d+1,max(0,x-d):x+d+1]
        return np.mean(abs(pre[a]-final[a]))
    ordered=sorted(candidates,key=coverage,reverse=True)
    if contact is not None:
        ordered=contact(t,im,start,ordered)
    x,y,r=ordered[0]
    colors,q,u,v=track(im[start:],x,y,r)
    return dict(t=t[start:]-t[start],onset=t[start],c=colors,q=q,u=u,v=v,
        geometry=np.array([r,coverage(ordered[0]),coverage(ordered[1]) if len(ordered)>1 else 0,len(ordered),fps,x,y]))

def run(item):
    path,out=item
    a=np.load(path)
    v=traces(a['t'],a['im'],int(a['start']),float(a['fps']))
    np.savez(out,**(v or {}))

if __name__=='__main__':
    for src in map(Path,sys.argv[1:]):
        files=sorted(src.glob('*.npz'))
        folder=Path('traces')/src.parent.name/src.name
        folder.mkdir(exist_ok=True,parents=True)
        with ProcessPoolExecutor(int(os.getenv('THREADS','5'))) as pool:
            list(pool.map(run,[(f,folder/f.name) for f in files],chunksize=5))
        print(folder,len(files),flush=True)

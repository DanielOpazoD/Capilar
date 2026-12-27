"""Una sola ancla por toma. Registrar contornos, buscar la huella una vez y releerla."""
import cv2 as cv
import numpy as np
from malla50 import lattice
from plantilla44 import templates,edges,offset
from centro_optico50 import UV
from observar48 import checkpoint

cv.setNumThreads(1)
EPS = 1.e-7
F = np.float32
# 49 puntos dentro de 0,38 radios aparentes, más dos franjas de referencia.
u,v = np.meshgrid(np.linspace(-1.,1.,9),np.linspace(-1.,1.,9))
CORE = .38*np.c_[u.ravel(),v.ravel()][(u*u+v*v).ravel()<=1.]
RIM = np.array([(s*x,y) for s in (-1,1) for x,y in
       [(.18,-.87),(.53,-.69),(.79,-.40),(.88,.05),(.87,.55),(.88,1.),(.85,1.50),
        (.84,2.),(.84,2.45),(.48,1.45),(.50,2.15)]]+[(0.,-.88),(0.,1.48),(0.,2.16)])
LK = dict(winSize=(11,11),maxLevel=1,criteria=(3,14,.025),flags=cv.OPTFLOW_USE_INITIAL_FLOW)

def align(ref,frame,points,base,delta,r):
    """Semejanza 2D robusta directa, sin acumular movimientos entre cuadros."""
    fallback = np.r_[base+delta,1.,0.,0.]
    if len(points)<7:
        return fallback
    q,seen,err = cv.calcOpticalFlowPyrLK(ref,frame,points,(points+delta).astype('f'),**LK)
    back,visible,_ = cv.calcOpticalFlowPyrLK(frame,ref,q,points.copy(),**LK)
    ok = (seen[:,0]>0)&(visible[:,0]>0)&(err[:,0]<24.)&(np.linalg.norm(back-points,axis=1)<.85)
    ok &= np.linalg.norm(q-points-delta,axis=1)<max(4.,.55*r)
    if ok.sum()<7:
        return fallback
    # Multiplicar por un complejo ajusta conjuntamente escala y giro.
    p = (points[ok]-base)@np.array([1.,1.j])
    y = (q[ok]-base)@np.array([1.,1.j])
    weights = np.ones(len(p))
    for _ in range(3):
        w = weights/weights.sum()
        x0,y0 = w@p,w@y
        spread = w@(abs(p-x0)**2)
        if spread<.31*r*r:
            return fallback
        a = (w*np.conjugate(p-x0))@(y-y0)/spread
        b = y0-a*x0
        error = abs(a*p+b-y)
        weights = 1./(1.+(error/.65)**2)
    if (np.sum(error<1.05)<6 or not .86<abs(a)<1.16 or abs(np.angle(a))>.31
            or abs(b-complex(*delta))>max(2.35,.22*r)):
        return fallback
    return np.r_[base+[b.real,b.imag],a.real,a.imag,float((error<1.05).sum()/len(points))]

def frames(path,end,start,index):
    """Decodificación acotada. Conservar el primer cuadro, el ancla y los cuadros útiles."""
    cap = cv.VideoCapture(str(path),cv.CAP_FFMPEG,[cv.CAP_PROP_N_THREADS,1])
    j,t,images = 0,[],[]
    anchor = None
    try:
        while True:
            ok,im = cap.read()
            if not ok:
                break
            stamp = cap.get(cv.CAP_PROP_POS_MSEC)/1000.
            if stamp>end+EPS:
                break
            if j==0 or j==index or stamp>=start-EPS:
                if im.shape[1]>im.shape[0]:
                    im = cv.rotate(im,cv.ROTATE_90_CLOCKWISE)
                h,w = im.shape[:2]
                if max(h,w)>640:
                    im = cv.resize(im,(max(1,round(w*640/h)),640),interpolation=cv.INTER_AREA)
                if j==index:
                    anchor = im
                if j==0:
                    rest = im
                if stamp>=start-EPS:
                    images.append(im)
                    t.append(stamp)
            j += 1
    finally:
        cap.release()
    if anchor is not None and images:
        return np.array(t),images,anchor,rest

def projection(matrix,points):
    x,y,c,s,_ = matrix.T
    u,v = points.T
    return np.stack((x[:,None]+np.outer(c,u)-np.outer(s,v),
                     y[:,None]+np.outer(s,u)+np.outer(c,v)),axis=2)

def sample(images,matrix,points):
    h,w = images[0].shape[:2]
    xy = ((projection(matrix,points)+.5)*[w/90.,h/160.]-.5).astype('f')
    inside = ((xy>=0.)&(xy<=[w-1,h-1])).all(2)
    out = []
    for k in range(0,len(xy),32):
        a = xy[k:k+32]
        x = a[:,:,0].clip(0,w-1)
        y = a[:,:,1].clip(0,h-1)+h*np.arange(len(a),dtype='f')[:,None]
        chunk = np.vstack(images[k:k+32])
        out.append(cv.remap(chunk.astype('f'),x,y,cv.INTER_LINEAR))
    return np.vstack(out)[:,:,::-1]/F(255.),inside

def motion(path,z,end):
    if not z:
        return
    m = z['m']
    age = z['at']-m['onset']
    if end<m['at']-EPS or not 3.4<=end-m['onset']<=10.+EPS:
        return
    ids = np.flatnonzero((age>=.45)&(z['at']<=end+EPS)&(z['support']>=.4)&(z['spread']<1.25))
    if len(ids)<24 or age[ids[0]]>.85 or end-z['at'][ids[-1]]>.36 or np.diff(age[ids]).max()>.55:
        return
    decoded = frames(path,end,m['onset']+.40,m['index'])
    if not decoded:
        return
    t,im,anchor,rest = decoded
    frames_ix = abs(t[:,None]-z['at'][ids]).argmin(0)
    if abs(t[frames_ix]-z['at'][ids]).max()>.002:
        return
    images = [im[k] for k in frames_ix]
    grid = lattice(m)
    base = grid[544]
    r = m['radius']
    a = np.deg2rad(m['pose'][2])
    turn = np.array([[np.cos(a),np.sin(a)],[-np.sin(a),np.cos(a)]])
    points = (m['origin']+r*RIM@turn).astype('f')
    points = points[((points>4)&(points<[86,156])).all(1)]
    def small(frame):
        return cv.resize(frame,(90,160),interpolation=cv.INTER_AREA)
    src = small(anchor)
    ref = np.ascontiguousarray(src[:,:,2])
    def register(frame,d):
        return align(ref,np.ascontiguousarray(small(frame)[:,:,2]),points,base,d,r)
    mat = np.array([register(im,d) for im,d in zip(images,z['delta'][ids],strict=True)])
    # La transformación hacia el reposo se mantiene fuera del registro temporal.
    pre = None
    if z.get('rest') is not None and z['rest_support']>=.38:
        d,w,_ = offset(edges(small(rest)),templates(edges(src),m))
        if w>=.38:
            pre = register(rest,d)
    return dict(ids=ids,images=images,mat=mat,pre=pre,rest=rest,base=base,turn=turn,
              shaft=grid[1089:]-base,r=r,age=age[ids],end=end-m['onset'],at=end)

def locate(v):
    """Tres contrastes respecto de la misma ventana inicial, todos anteriores al cierre."""
    end = v['end']
    windows = [(.65,1.1)]+[(1.1+(end-1.1)*a,1.1+(end-1.1)*b)
                          for a,b in ((.10,.23),(.43,.56),(.78,.97))]
    gap = abs(v['age'][:,None]-np.concatenate([np.linspace(a,b,6) for a,b in windows]))
    ix = gap.argmin(0)
    if gap.min(0).max()>.26:
        return
    p = np.vstack([UV*v['r'],v['shaft']])
    rgb,inside = sample([v['images'][i] for i in ix],v['mat'][ix],p)
    rgb = np.median(rgb.reshape(4,6,-1,3),axis=1)
    n = len(UV)
    logs = 100.*np.log(rgb.clip(.025,.98))
    rel = logs[:,:n]-np.median(logs[:,n:],axis=1,keepdims=True)
    red,g,b = np.moveaxis(rel,2,0)
    c = .45*g+b-1.45*red
    rr,gg,bb = np.moveaxis(rgb[:,:n],2,0)
    skin = ((rr>.16)&(rr<.975)&(rr>1.04*gg)&(rr>1.08*bb)).all(0)
    factor = np.maximum(0.,1.-(UV**2).sum(1)/1.16)**.20
    reliable = (inside[:,:n].all(0)&skin)*factor/(1.+(np.ptp(red,axis=0)/9.)**2)
    centers = []
    for delta in c[0]-c[1:]:
        val = cv.GaussianBlur((delta*reliable).reshape(41,41),(0,0),1.2).ravel()
        cap = max(2.5,float(np.percentile(val,96)))
        w = np.maximum(0.,np.minimum(val,cap)-max(1.8,.23*cap))**1.5
        if w.sum()>=80. and (w>0.).sum()>=48:
            centers.append(np.average(UV,axis=0,weights=w))
    if len(centers)<2:
        return
    center = np.median(centers,axis=0)
    spread = np.linalg.norm(centers-center,axis=1).max()
    return dict(shift=center*v['r'],spread=float(spread),votes=len(centers))

def track(v,center):
    """La misma región material se proyecta hacia todas las fechas, incluido el primer bloque."""
    points = np.vstack([center+v['r']*CORE@v['turn'],v['shaft']])
    rgb,inside = sample(v['images'],v['mat'],points)
    if not inside[:,:49].all() or inside[:,49:].mean()<.95:
        return
    rest = None
    if v['pre'] is not None:
        col,valid = sample([v['rest']],v['pre'][None],points)
        if valid[0,:49].all() and valid[0,49:].mean()>=.95:
            rest = col[0]
    target = np.linspace(.6,v['end']-.16,31)
    ix = np.argsort(abs(v['age'][:,None]-target),axis=0,kind='stable')[:3].T
    return np.median(rgb[ix],axis=1),rest,ix

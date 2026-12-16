"""Alineación directa contra rasgos anatómicos, sin integrar desplazamientos cuadro a cuadro."""
import cv2 as cv
import numpy as np


def edges(frame):
    # Canal rojo, fuerte en los bordes de la piel. Saturar la contribución del brillo.
    z = cv.GaussianBlur(frame[:,:,2].astype('f'),(3,3),.65)
    gx = cv.Sobel(z,cv.CV_32F,1,0)
    gy = cv.Sobel(z,cv.CV_32F,0,1)
    return np.stack((gx,gy),2).clip(-90.,90.)


def templates(ref,m):
    x,y = m['origin']
    r = m['radius']
    reach = int(np.clip(np.ceil(r*.65),7,11))
    out = []
    for u,v,w,h in [(0.,.27,1.18,1.38),(-.7,.61,.62,1.3),(.7,.61,.62,1.3),(0.,1.63,1.1,.77)]:
        a,b = max(reach,round(x+r*(u-w))),min(90-reach,round(x+r*(u+w)))
        c,d = max(reach,round(y+r*(v-h))),min(160-reach,round(y+r*(v+h)))
        if b-a<7 or d-c<7:
            continue
        pattern = ref[c:d,a:b].copy()
        if pattern.std()<3.5:
            continue
        out.append((pattern,(c-reach,d+reach,a-reach,b+reach),reach))
    return out


def offset(target,parts):
    votes = []
    for ref,(y,b,x,a),r in parts:
        scores = cv.matchTemplate(target[y:b,x:a],ref,cv.TM_CCORR_NORMED)
        _,prob,_,(i,j) = cv.minMaxLoc(scores)
        if prob<.45 or max(abs(i-r),abs(j-r))>=r:
            continue
        def refine(l,m,u):
            return .5*(u-l)/max(.000001,2*m-u-l)
        di = refine(scores[j,i-1],prob,scores[j,i+1])
        dj = refine(scores[j-1,i],prob,scores[j+1,i])
        votes.append((i-r+di,j-r+dj,prob))
    if not votes:
        return np.zeros(2),0.,99.
    v = np.array(votes)
    # Se elige el máximo de consenso entre contornos. Exigir solapamiento entre parches.
    d = np.linalg.norm(v[:,None,:2]-v[None,:,:2],axis=2)
    w = v[:,2]**3
    k = int(np.argmax((d<1.25)@w))
    ok = d[k]<1.25
    pos = np.average(v[ok,:2],axis=0,weights=w[ok])
    return pos,float(v[ok,2].sum()/len(parts)),float(d[k,ok].max())

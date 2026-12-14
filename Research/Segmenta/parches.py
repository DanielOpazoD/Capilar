"""Etiquetado débil. Usar el eje distal como ancla, medir ambas paredes y recortar en DIP."""
import json,cv2 as cv,numpy as np
from collections import defaultdict,Counter
cv.setNumThreads(1)
Y,X=np.mgrid[-34:81,-58:59].astype('float32')/50
V,U=(np.mgrid[:32,:32].astype('float32')-15.5)*(2.2/32)
def sample(src,coords):
 h,w=src.shape[:2]
 tip,dip=np.array(coords,dtype=float).reshape(2,2)*[w,h]
 length=np.linalg.norm(dip-tip)
 if not 25<length<175:return
 ex,ey=(dip-tip)/length
 def warp(x,y):
  return cv.remap(src,(tip[0]+x*ey+y*ex).astype('f'),(tip[1]-x*ex+y*ey).astype('f'),cv.INTER_LINEAR,borderValue=(255,255,255))
 def skin(im):
  r,g,b=im.astype('int16').transpose(2,0,1)
  return cv.morphologyEx(((r-g>8)&(r-b>10)&(g>20)).astype("uint8"),cv.MORPH_CLOSE,np.ones((3,1),np.uint8))
 mask=skin(warp(X*length,Y*length))
 # Each row must have a run of tissue through the predicted distal axis.
 def rows(mask,center):
  left=center-(mask[:,center::-1]==0).argmax(1)+1
  right=center+(mask[:,center:]==0).argmax(1)-1
  left[mask[:,center]==0]=999
  right[mask[:,center]==0]=-999
  return left,right
 l,r=rows(mask,58)
 ok=(Y[:,0]>=.12)&(Y[:,0]<.55)&(r-l>19)&(r-l<61)
 if ok.sum()<15:return
 d=np.median((r-l+1)[ok])
 mid=np.median((l+r)[ok])/2
 if np.std((r-l)[ok])>.11*d or abs(mid-58)>.22*d:return
 j=round(mid)
 y=np.flatnonzero(mask[:43,j]==0)
 if not y.size or y[-1]<5 or y[-1]>38:return
 top=y[-1]+1
 bottom=min(84,top+1.06*d)
 if bottom-top<.8*d or d*length<1050:return
 im=warp((mid-58+U*d)*length/50,(top-34+(.55+V)*d)*length/50)
 sk=skin(im);l,r=rows(sk,16)
 use=(l>=5)&(r<=26)&(r-l>=3)&(V[:,0]>=-.55)&(V[:,0]<((bottom-top)/d-.55))
 x=np.arange(32)[None,:]
 valid=(x>=l[:,None])&(x<=r[:,None])&use[:,None]
 if (np.diff(np.where(use)[0])!=1).any() or not 158<=valid.sum()<=246 or valid[13:19,12:20].sum()<48:return
 return im,valid.astype('u1'),sk
if __name__=='__main__':
 poses=defaultdict(list)
 for line in open('build/pose.txt'):
  name,digit,*coords,conf=line.split()
  poses[name].append((digit,coords))
 out=[]
 for item in json.load(open('build/real.json')):
  src=cv.imread('build/inputs/'+item['file'])[:,:,::-1].copy()
  for digit,coords in poses[item['file']]:
   data=sample(src,coords)
   if data is not None:out.append((*data,item['set'],item['group'],item['file']+'-'+digit))
 a,b,c,s,g,f=map(np.array,zip(*out))
 np.savez_compressed('build/patches.npz',rgb=a,target=b,skin=c,split=s,group=g,name=f)
 for part in np.unique(s):
  ix=np.where(s==part)[0];print(part,len(ix),len(set(g[ix])),len(set(x.split('-')[0]for x in f[ix])))
 tile=[]
 for k in np.random.default_rng(121).choice(np.where(s=='train')[0],60,False):
  im=a[k].copy();im[b[k]>0]=im[b[k]>0]*.55+[0,110,80]
  tile.append(np.hstack((a[k],im)))
 cv.imwrite('build/labels.jpg',cv.resize(np.vstack([np.hstack(tile[k:k+6]) for k in range(0,60,6)])[:,:,::-1],None,fx=2,fy=2,interpolation=cv.INTER_NEAREST))

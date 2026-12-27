"""Gemelos contrafactuales. Todas las máscaras se calculan en el renderizador."""
from concurrent.futures import ProcessPoolExecutor
from functools import partial
from pathlib import Path
import sys

import cv2 as cv
import numpy as np

from escena import palette, LIGHT
from fisica import rotation, intersect, lighting, unit, rays, encode

cv.setNumThreads(1)
D = rays(90)
F = np.float32
LABELS = ('fondo','pulpejo','falange','vecino','operador','uña','guante')
H, W = 64, 48


def reduced(rgb, mask=False):
    return cv.resize(rgb[:128], (W,H), interpolation=cv.INTER_NEAREST_EXACT if mask else cv.INTER_AREA)


def shift(im, delta, label=False):
    a = np.array([[1.,0.,delta[0]],[0.,1.,delta[1]]],dtype=F)
    return cv.warpAffine(im,a,(90,160),flags=cv.INTER_NEAREST if label else cv.INTER_LINEAR,
                         borderMode=cv.BORDER_REPLICATE)


class Hand:
    """Modelo de varias falanges y un operador. No hay información temporal en la mano en reposo."""
    def __init__(self, seed):
        rng = self.rng = np.random.default_rng(seed)
        u = rng.uniform
        self.n = 3 if seed%4==0 else 2
        self.glove = bool((seed//4)%2)
        self.sign = 1 if (seed//8)%2 else -1
        self.index = rng.choice(self.n,2,replace=False).tolist()
        self.direction = self.sign*u(69,106)
        self.off = np.array([u(-1.5,1.5),u(-1.8,1.8),-6.7])
        self.material = np.array([[.021,.19,.44],[.42,.50,.58],[.20,.08,.42],[.031,.28,.18]])[rng.integers(4)]
        pig, sat = u(.025,.21), u(.82,.995)
        z = u(118,154) if self.n==2 else u(161,184)
        x = u(-6,6) if self.n==2 else u(-1.6,1.6)
        y = u(-18,-6)
        step = u(16.8,20.1)
        roll = u(-7,7)
        self.bg = (u(.015,.091)*(1+.55*D[:,:,0,None])*rng.uniform(.55,1.4,3)).astype(F)
        self.rest = self.bg.copy()
        self.owner = np.full((160,90),-1,'int16')
        self.depth = np.full((160,90),np.inf)
        self.pad = np.zeros((160,90),bool)
        self.centers, self.points, self.colors = [],[],[]
        self.flash = np.zeros((160,90),dtype=F)
        self.weight = self.flash.copy()
        for j in range(self.n):
            center = np.array([x+step*(j-(self.n-1)/2), y+u(-4.4,4.4),z+u(-4,4)])
            rot = rotation(u(-23,23),u(-15,15),roll+u(-4,4))
            p = center + rot @ [0.,0.,-6.6]
            self.points.append(p)
            self.centers.append(np.array([44.5,79.5])+270*p[:2]/p[2])
            dep, xyz, _, coeff, spec, w = palette(D,center,rot,pig,sat,.037)
            mask = dep<self.depth
            ids = mask[np.isfinite(dep)]
            self.owner[mask] = j
            self.depth[mask] = dep[mask]
            self.rest[mask] = coeff[0,ids]
            self.pad[mask] = xyz[:,:,1][mask]<10
            self.flash[mask],self.weight[mask] = spec[ids],w[ids]
            layer = np.zeros((3,160,90,3),dtype=F)
            layer[:,mask] = coeff[1:,ids]
            self.colors.append(layer)
        self.centers = np.array(self.centers)
        self.gain = rng.uniform(.81,1.21,3).astype(F)*F(u(.83,1.43))
        self.gamma = u(1.85,2.42)
        self.blur = u(.47,1.04)
        self.noise = u(.001,.006)
        self.phase = u(-3.14,3.14)
        self.mag = u(.3,4.5)
        self.shine = u(.003,.12)
        self.duration = u(.215,.50)
        self.bare = rng.uniform(.63,1.2)*np.array([.51,.24,.15])
        self.masks = {}
        self.ops = {}

    def operator(self,j,q=0.):
        if q==0. and j in self.ops:
            return self.ops[j]
        p = self.points[j]+self.off+q*np.array([self.sign*42,-3.,-9.])
        dep, xyz, n = intersect(D,p,rotation(0,0,-self.direction),(8.7,10.5,6.7))
        visible = dep<self.depth
        diff,gloss,_ = lighting(n[visible],-unit(D[visible]),LIGHT)
        rgb = diff[:,None]*(self.material if self.glove else self.bare)
        ids = np.full(len(rgb),6 if self.glove else 4,'uint8')
        if not self.glove:
            a,b,c = xyz[visible].T
            nail = ((a/5.7)**4+((b+1.8)/6.7)**4<1)&(c<0)
            rgb[nail] = diff[nail,None]*[.67,.36,.30]
            ids[nail] = 5
        rgb += (.065 if self.glove else .13)*gloss[:,None]
        shade = 1.-.43*cv.GaussianBlur(visible.astype(F),(0,0),3.65)
        out = visible, rgb.astype(F), ids, shade
        if q==0.:
            self.ops[j] = out
        return out

    def labels(self,j):
        if j not in self.masks:
            after = np.where(self.owner==j,np.where(self.pad,1,2),np.where(self.owner<0,0,3)).astype('uint8')
            before = after.copy()
            a,_,b,_ = self.operator(j)
            before[a] = b
            self.masks[j] = before,after
        return self.masks[j]

    def render(self,j,rem=0.,q=1.,shine=0.,gain=1.,delta=(0.,0.),light_on=None,decoy=None):
        rgb = self.rest.copy()
        if rem:
            b,c,e = self.colors[j]
            d = F(rem)*(self.owner==j)
            rgb += d[:,:,None]*(b+F(rem)*(c+F(rem)*e))
        if shine:
            ref = j if light_on is None else light_on
            rgb += (self.flash*(self.owner==ref)*F(shine))[:,:,None]
        if decoy is not None:
            k,v,flare = decoy
            b,c,e = self.colors[k]
            rgb += (self.owner==k)[:,:,None]*(v*(b+v*(c+v*e))+(self.flash*flare)[:,:,None])
        if q<1.:
            mask,op,_,shade = self.operator(j,q)
            rgb *= shade[:,:,None]
            rgb[mask] = op
        rgb = cv.GaussianBlur(rgb,(0,0),self.blur)
        if any(delta):
            rgb = shift(rgb,delta)
        rgb *= self.gain*gain
        rgb += self.rng.standard_normal(rgb.shape,dtype=F)*F(self.noise)
        return np.rint(255*encode(rgb,self.gamma)).astype('uint8')


def examples(seed, twins=False):
    hand = Hand(seed)
    rng = hand.rng
    out = []
    # Misma toma final en los dos casos. El color residual no revela el dedo.
    common = hand.render(0)
    for j in hand.index:
        pre,post = hand.labels(j)
        before = hand.render(j,.97,0.,gain=F(rng.uniform(.85,1.13)))
        for k in range(1 if twins else 2):
            delta = (0.,0.) if not k else rng.uniform(-5,5,2)
            after = common if not k else hand.render(j,rng.uniform(0,1),shine=rng.uniform(.01,.28),
                                                     delta=delta,light_on=rng.integers(hand.n))
            frames = np.concatenate([reduced(before),reduced(after)],axis=2)
            labels = np.stack([reduced(pre,True),reduced(shift(post,delta,True),True)])
            out.append((frames,labels,hand.centers[j]+delta))
    return out


def dataset(first,n,dest,twins=False):
    with ProcessPoolExecutor(8) as p:
        rows = [q for pair in p.map(partial(examples,twins=twins),range(first,first+n),chunksize=6) for q in pair]
    x,y,c = map(np.stack,zip(*rows,strict=True))
    np.savez(dest,x=x,y=y,c=c.astype(F),seed=np.repeat(np.arange(first,first+n),len(rows)//n))
    print(dest,x.shape,y.shape,c.min(0),c.max(0),flush=True)


if __name__=='__main__':
    folder = Path(sys.argv[1])
    if sys.argv[2]=='entrenar':
        dataset(320001,1200,folder/'formar.npz')
        dataset(330001,80,folder/'desarrollo.npz',True)
    elif sys.argv[2]=='examinar':
        dataset(340001,160,folder/'gemelos.npz',True)
    else:
        raise ValueError(sys.argv[2])

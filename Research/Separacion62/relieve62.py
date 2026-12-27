"""Generador MP4 de prueba. Reproyección local de la superficie visible y normales en coordenadas de la cámara."""
import cv2 as cv
import numpy as np
from banco51 import CameraMotion

def normalize(a):
    return a/np.maximum(np.linalg.norm(a,axis=-1,keepdims=True),1.e-7)

def pose(c,t):
    t=np.maximum(0.,np.asarray(t))
    ramp=1.-np.exp(-t*3.4)
    a=c['tilt']*np.pi/180.
    phase=c['phi62']
    yaw=a*ramp*(.72*np.sin(t*.92+phase)+.28*np.sin(t*2.15))
    pitch=a*ramp*.62*np.cos(t*1.26+.65*phase)
    height=c['depth62']*ramp*np.exp(-t/.95)
    return np.stack((yaw,pitch,height),-1)

class Tissue(CameraMotion):
    """Aproximación local de primer orden, sin inventar la cara oculta."""
    def __init__(self,c,hand):
        super().__init__(c)
        h,w=hand.depth.shape
        F=w*3.
        self.focal=F
        self.center=np.array([(w-1)*.5,(h-1)*.5],np.float32)
        target=hand.owner==hand.target
        z=np.where(target,hand.depth,0.)
        xyz=(hand.d*z[...,None]).astype('f')
        edge=cv.distanceTransform(target.astype('uint8'),cv.DIST_L2,3)
        nearby=(np.abs(xyz-hand.point)<[13.,18.,13.]).all(2)
        nearby[[0,-1],:]=False
        nearby[:,[0,-1]]=False
        y,x=np.where((edge>1.38)&nearby)
        p=xyz[y,x]
        self.y,self.x=y,x
        self.p=p
        self.rel=(p-hand.point-[0.,0.,4.5]).astype('f')
        self.fade=np.minimum(1.,(edge[y,x]-1.)*.4)*np.exp(-((p[:,1]-hand.point[1])/13.)**4).astype('f')
        self.bend=np.exp(-np.sum((p[:,:2]-hand.point[:2])**2,1)/41.).astype('f')
        gradx=xyz[y,x+1]-xyz[y,x-1]
        grady=xyz[y+1,x]-xyz[y-1,x]
        self.normal=normalize(np.cross(grady,gradx))
        self.orig=np.array([x,y],np.float32).T
        self.view=-normalize(p)
        self.light=normalize(np.array([.31,-.25,-1.],np.float32))
        self.prev=self.normal@self.light
        self.traj=pose(c,np.arange(10*c['fps']+1)/c['fps'])
        self.shine=[0.]
        self.drift=[0.]
        key=tuple(c[k] for k in ('fps','tilt','phi62','depth62','focus62','span62','shine62','peak62'))
        if getattr(hand,'motion_key',None)!=key:
            hand.motion_key=key
            hand.lookup62={}
        self.lookup=hand.lookup62

    def project(self):
        r=self.r
        t=(self.n+1)/r['fps']
        yaw,pitch,bend=self.traj[self.n+1]
        rot=cv.Rodrigues(np.array([pitch,yaw,0.],np.float32))[0]
        delta=self.rel@(rot-np.eye(3,dtype='f')).T
        delta[:,2]+=self.bend*bend
        delta*=self.fade[:,None]
        moved=self.p+delta
        flow=moved[:,:2]*(self.focal/moved[:,2:])+self.center-self.orig
        # Muestreo inverso local. El borde permanece fijo para evitar huecos.
        source=(self.orig-flow).astype('f').reshape((-1,1,2))
        normal=normalize(self.normal@rot.T)
        shade=(normal@self.light-self.prev)*.37
        highlight=np.zeros(len(self.y),'f')
        if r['shine62']>0.:
            u=t-r['peak62']
            light=normalize(np.array([.22*np.sin(u*1.32+r['phi62']),.18*np.sin(u*.91),-1.],'f'))
            h=normalize(self.view+light)
            cosine=np.clip((normal*h).sum(1),0.,1.)
            highlight=r['shine62']*np.exp(-.5*(u/r['span62'])**2)*cosine**r['focus62']
        return source,(1.+shade*self.fade).astype('f')[:,None],(highlight*self.fade).astype('f')[:,None],float(np.linalg.norm(flow,axis=1).mean())

    def warpAffine(self,im,affine,size,**kwargs):
        if self.n not in self.lookup:self.lookup[self.n]=self.project()
        source,light,flash,drift=self.lookup[self.n]
        if self.r['tilt'] or self.r['shine62']:
            color=cv.remap(im,source,None,cv.INTER_LINEAR,borderMode=cv.BORDER_REPLICATE)[:,0]
            im[self.y,self.x]=color*light+flash
        self.shine.append(float(flash.mean()))
        self.drift.append(drift)
        return super().warpAffine(im,affine,size,**kwargs)

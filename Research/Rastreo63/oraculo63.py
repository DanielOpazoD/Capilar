"""Solo simulación. Seguir coordenadas materiales a través de la deformación y la cámara."""
import cv2 as cv
import numpy as np
from banco51 import transport
from relieve62 import pose

def labels(cfg,h,cam,truth,g):
    ratio=cfg['width']/90.
    step=g['radius']/9.
    ts=np.maximum(g['times']-cfg['start'],0.)
    tref=max(g['reference']-cfg['start'],0.)
    ticks=np.rint(np.r_[tref,ts]*cfg['fps']).astype(int)
    ref=g['grid'].reshape(-1,2)
    native=(ref+.5)*ratio-.5
    angles=pose(cfg,ts)
    def affine(p,m):return p@m[:,:2].T+m[:,2]
    mat=np.stack([transport(cfg,k/cfg['fps']) for k in ticks])
    initial=affine(native,cv.invertAffineTransform(mat[0]))
    vol=np.zeros((*h.depth.shape,3),'f')
    def field(k):
        if k:
            source,_,light,_=cam.lookup[k-1]
            vol[cam.y,cam.x,:2]=cam.orig-source[:,0]
            vol[cam.y,cam.x,2]=light[:,0]
        else:vol.fill(0.)
    def interp(x):return cv.remap(vol,x.astype('f')[:,None],None,cv.INTER_LINEAR)[:,0]
    field(ticks[0])
    material=initial-interp(initial)[:,:2]
    def owner(x):
        return cv.remap((h.owner==h.target).astype('f'),x.astype('f')[:,None],None,cv.INTER_LINEAR)[:,0]>.97
    ok=owner(material)&owner(initial)
    # Coord. nativa del punto antes de la proyección inversa local y la transformación de cámara.
    fixed=(material+.5)/ratio-.5
    loc,x,y,a,trail=h.light(cfg,ts,h.depth.shape[1])
    centers=fixed-h.xy
    intensity=a[:,None]*np.exp(-.5*((centers[None]-trail[:,None])**2).sum(-1)/cfg['radius']**2)
    points=[]
    for i,k in enumerate(ticks[1:]):
        field(k)
        # El simulador muestrea I(p − u(p)). Resolver p − u(p) = p_material por punto fijo.
        p=material
        for _ in range(6):p=material+interp(p)[:,:2]
        v=interp(p)
        residual=np.linalg.norm(p-v[:,:2]-material,axis=1)
        final=(affine(p,mat[i+1])+.5)/ratio-.5
        inside=ok&owner(p)&(residual<.12)&(final>0.).all(1)&(final<[89.,159.]).all(1)
        flow=(final-ref-g['shift'][i])@np.linalg.inv(g['axes'])
        glare=intensity[i]+v[:,2]
        points.append(np.column_stack((flow,inside,glare)))
    flow=np.stack(points).reshape(64,8,6,4)
    curve=np.interp(ts,*truth)
    aux=np.column_stack((curve,angles))
    assert np.isfinite(flow).all() and np.isfinite(aux).all()
    return flow.astype('f'),aux.astype('f'),step

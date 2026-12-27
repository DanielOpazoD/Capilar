"""Contraste que persiste a igual iluminación y cambio reversible en coordenadas de tejido."""
import numpy as np
from scipy.ndimage import gaussian_filter1d
from campo55 import encode,middle
from registro55 import STEPS

def permanence(rgb,aux):
    t = aux[:,:,0]
    raw = (rgb.astype('f')/65535.).clip(.025,.98)
    q = 100.*np.log(raw)
    q -= np.median(q[:,-4:],axis=1,keepdims=True)
    ref = .5*(middle(q[:,:,50:68])+middle(q[:,:,68:86]))
    patches = q[:,:,:25]-ref[:,:,None]
    red,green,blue = gaussian_filter1d(patches,.84,axis=1,mode='nearest').transpose(3,0,1,2)
    color = blue-red+.45*(green-red)
    # La intensidad roja es un indicio imperfecto de iluminación. La regresión usa
    # diferencias espaciales en cada instante para preservar cambios comunes.
    def unshared(x):
        return x-x.mean(2,keepdims=True)
    x,y = unshared(red),unshared(color)
    num = gaussian_filter1d((x*y).sum(2),2.,axis=1)
    den = gaussian_filter1d((x*x).sum(2),2.,axis=1)
    slope = (num/(den+32.)).clip(-.5,2.)
    low = np.partition(red,5,axis=1)[:,5:6]
    glare = (red-low).clip(0.)
    corrected = color-slope[:,:,None]*glare
    corrected -= np.median(corrected[:,-4:],axis=1,keepdims=True)
    quiet = 1./(1.+(glare/3.)**2)
    mean = lambda c,w: (w*c).sum(2)/w.sum(2).clip(.0001)
    guard = mean(color,quiet)
    clean = mean(corrected,quiet)
    dt = t[:,1:2]-t[:,:1]
    out = [middle(glare),glare.std(2),slope,quiet.mean(2),guard,clean,middle(corrected),
           corrected.std(2),-np.gradient(clean,axis=1)/dt]
    # Antes, durante y después de una excursión. Todos los instantes están
    # dentro del prefijo. Conservar explícitamente si falta el futuro local.
    i = np.arange(STEPS)[None,:]
    j = np.arange(len(t))[:,None]
    for dist in (.46,1.32,2.25):
        shift = np.rint(dist/dt).astype(int).clip(1,STEPS-1)
        a,b = (i-shift).clip(0),(i+shift).clip(max=STEPS-1)
        left,right = color[j,a],color[j,b]
        rl,rr = red[j,a],red[j,b]
        # Solo la porción del escalón que se conserva en ambos tiempos.
        rise = left-color
        hold = left-right
        kept = np.minimum(rise,hold).clip(0.)
        returned = (rise-kept).clip(0.)
        equal = 1./(1.+((rl-rr)/1.6)**2)
        w = equal*np.sqrt(quiet[j,a]*quiet[j,b])
        trip = ((red-rl)*(red-rr)>0.) & (abs(red-rl)>2.)
        out.extend([(b-i)/shift,equal.mean(2),mean(hold,w),mean(kept,w),mean(returned,w),
                    (kept>.55).mean(2),(returned>.55).mean(2),trip.mean(2),
                    (trip*(abs(hold)<.65)).mean(2),((corrected[j,a]-corrected[j,b])).mean(2)])
    z = np.stack(out,axis=2).astype('f')
    if not np.isfinite(z).all():
        raise ValueError('Secuencia óptica inválida')
    return z

def representation(rgb,aux):
    return np.concatenate([encode(rgb,aux),permanence(rgb,aux)],axis=2)

if __name__=='__main__':
    import sys,time
    from banco56 import ROOT
    from datos55 import data
    from objetivos56 import SETS
    for k in sys.argv[1:] or SETS:
        start = time.monotonic()
        a,b,_ = data(k)
        m = np.concatenate([permanence(a[i:i+128],b[i:i+128]) for i in range(0,len(a),128)])
        np.save(ROOT/f'retencion-{k}.npy',m)
        print(k,m.shape,round(time.monotonic()-start,1),flush=True)

"""Prueba negativa de identificabilidad. Sin convertir contraste residual en saturación sanguínea."""
import numpy as np

def footprint(x,rest):
    # Plano independiente en cada imagen. Evitar que el velo global se proyecte en la huella.
    yy,xx=np.mgrid[-1:1:12j,-1:1:10j]
    design=np.stack([xx.ravel(),yy.ravel(),np.ones(xx.size)],axis=1)
    inverse=np.linalg.pinv(design)
    def remove(z):
        p=z[...,1:13,1:11,:].astype('f')
        p=np.log((p[...,1]+8.)/(p[...,2]+8.))
        p=p.reshape(*p.shape[:-2],-1)
        return p-(p@inverse.T)@design.T
    a=remove(x)
    initial=remove(rest)
    # Cuadros alternos para separar la plantilla de la estimación de persistencia.
    seed=a[:,2:10:2].mean(1)-a[:,54::2].mean(1)
    energy=(seed**2).sum(1)
    amplitude=np.sqrt(energy/seed.shape[1])
    tr=np.einsum('btp,bp->bt',a[:,1::2],seed)/np.maximum(energy[:,None],1.e-8)
    blank=(initial*seed).sum(1)/np.maximum(energy,1.e-8)
    # Desconocemos qué parte del patrón es textura propia del pulpejo. Este experimento
    # deja constancia del sesgo si se supone, incorrectamente, una textura basal de cero.
    late=tr[:,-4:].mean(1)
    return dict(late=late,rest=blank,amp=amplitude,drift=tr[:,20:24].mean(1)-late)

def falsify(z,rows):
    d=footprint(z['x'],z['rest'])
    viewed=[rows[i] for i in z['index']]
    slow=np.array([(r['T'] or 0.)>=6 for r in viewed])
    stopped=np.array([r['kind']=='detenido' for r in viewed])
    rest=(z['support']>=.40)&(d['amp']>.005)
    return dict(n=int(rest.sum()),texture=int((rest&(abs(d['rest'])>=.04)).sum()),
                slow=np.percentile(d['late'][slow],[10,50,90]).tolist(),
                stopped=np.percentile(d['late'][stopped],[10,50,90]).tolist(),
                correlation=float(np.corrcoef(d['late'][rest],d['rest'][rest])[0,1]))

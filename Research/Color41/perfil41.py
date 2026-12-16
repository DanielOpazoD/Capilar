"""Cronómetro óptico. Perfilar tiempos con color recuperado incierto y amplitud positiva."""
import numpy as np
from scipy.ndimage import median_filter
from cromatico41 import color
from observar38 import AXIS

TIMES = np.arange(.50,32.01,.25)
SHAPE = np.array([.65,.81,1.,1.22,1.45,1.7,1.95])
GRID = 10.**(-(AXIS[None].astype(float)/np.repeat(TIMES,len(SHAPE))[:,None])**np.tile(SHAPE,len(TIMES))[:,None])
# Añadir dos leyes con dos velocidades en cada tiempo. Todas pasan por 0,1 en T.
Z = AXIS[None].astype(float)/TIMES[:,None]
MIX = .5*(10.**(-Z**.73)+10.**(-Z**1.8))
GRID = np.column_stack((GRID.reshape(len(TIMES),-1),MIX)).reshape(-1,len(AXIS))
LAW_COUNT = len(SHAPE)+1


def profile(x,c):
    mask = (x[:,-1]>.5)&(AXIS>=.65-1.e-6)
    ix = np.flatnonzero(mask)
    if len(ix)<9:
        return None
    raw = color(x[mask]).astype(float)
    ref = np.log(x[mask,150:204].reshape(-1,18,3).clip(.025,.99))
    shaft = np.median(ref[:,:,1]-ref[:,:,0],1)
    # Mantener coordenadas de color de la visita actual.
    y = median_filter(raw-.55*(shaft-np.median(shaft[-5:])).clip(-.06,.06),size=3,mode='nearest')
    noise = np.clip(np.median(abs(np.diff(y)))*1.4,.004,.025)
    # Reducir la influencia de los primeros cuadros si aún hay oclusión residual.
    weights = np.clip((AXIS[ix].astype(float)-.5)/.8,.20,1.)
    # Prior con incertidumbre explícita, en vez de imponer como verdad el último valor.
    alpha = np.clip(4.*(noise/max(c['optical_sd'],.003))**2,.10,18.)
    n = weights.sum()+alpha
    ybar = (weights@y+alpha*c['limit'])/n
    length = len(ix)
    g = GRID[:,ix[0]:ix[-1]+1] if ix[-1]-ix[0]+1==length else GRID[:,ix]
    m = g@weights
    norm = np.maximum((g*g)@weights-m*m/n,1.e-6)
    cov = g@(weights*(y-ybar))
    amp = np.maximum(0.,cov)/norm
    residual = np.maximum(0.,weights@((y-ybar)**2)+alpha*(c['limit']-ybar)**2-amp*cov)
    i = int(residual.argmin())
    if amp[i]<.025:
        return None
    # El perfil es diagnóstico. Su anchura no constituye un intervalo calibrado.
    temperature = max(3.*noise**2,3.*residual[i]/n)
    probability = np.exp(-.5*(residual-residual[i])/temperature)
    distribution = probability.reshape(-1,LAW_COUNT).sum(1)
    distribution /= distribution.sum()
    mean = float(distribution@TIMES)
    sd = float(np.sqrt(distribution@(TIMES-mean)**2))
    return dict(mode=float(TIMES[i//LAW_COUNT]),mean=mean,sd=sd,
                amplitude=float(amp[i]),limit=float(ybar-amp[i]*m[i]/n),
                error=float(np.sqrt(residual[i]/n)/amp[i]))

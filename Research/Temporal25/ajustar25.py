"""Ajuste de recuperación con origen fijo y regularización de forma y cola."""
import numpy as np
from scipy.optimize import least_squares


def fit(t,s):
    start = np.median(s[t<t[0]+.21])
    if start<.05:
        return None
    y = s/start
    # Balancear las muestras por tiempo transcurrido y no por FPS.
    weights = np.sqrt(np.minimum(.13,np.gradient(t))/.08)
    x0 = np.clip(2.3*np.trapezoid(np.clip(y,0,1),t)+t[0],.45,10)
    def resid(x):
        duration,a,shape,offset = x
        expected = a*np.exp(-np.log(10)*(t/duration)**shape)+offset
        return np.r_[(expected-y)*weights, .33*(shape-1.08),.15*(a-1.),offset*1.2]
    result = least_squares(resid,[x0,1.12,1.,0.],bounds=([.17,.67,.62,-.13],[12.,2.65,2.3,.13]),
                           loss='soft_l1',f_scale=.062,max_nfev=55)
    if not result.success:
        return None
    duration,a,shape,offset = map(float,result.x)
    return dict(duration=duration,shape=shape,scale=a,offset=offset,
                error=float(np.quantile(np.abs(result.fun[:-3]),.75)))

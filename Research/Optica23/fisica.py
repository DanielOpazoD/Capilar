"""Unidades de la geometría en mm, del tiempo en segundos y de la absorción en cm⁻¹."""
from pathlib import Path
import numpy as np

# Scott Prahl, https://omlc.org/spectra/hemoglobin/summary.html
NM, OXY, DEOXY = np.loadtxt(Path(__file__).with_name("hb.tsv")).T
# S. Jacques, https://omlc.org/spectra/melanin/mua.html
MEL = 1.70e12 * NM**-3.48
# Bandas de cámara genéricas, en orden RGB.
BANDS = np.exp(-.5*((NM[:, None]-[619, 540, 464])/[34, 29, 24])**2)
BANDS /= BANDS.sum(axis=0)


def tissue(fraction, pigment, path, sat=.92):
    """Atenuación efectiva en dos capas. Camino dérmico dispersivo aproximado."""
    blood = 2.303 * (150/64500) * (sat*OXY+(1-sat)*DEOXY)
    reduced = 18*(NM/550)**-1.2
    dermis = .105*np.sqrt(18/reduced)
    density = .012*np.asarray(pigment)[..., None]*MEL
    density = density + np.asarray(fraction)[..., None]*blood*dermis
    return (.76*np.exp(-np.asarray(path)[..., None]*density)) @ BANDS


def remaining(seconds, t90, shape):
    """Déficit local. También se ensaya una mezcla rápida y lenta, shape=0."""
    u = np.maximum(0, seconds)/np.asarray(t90)
    # Resolver una vez la escala de la mezcla para que en u=1 reste el 10 %.
    a = .65
    slow = -np.log((.10-a*np.exp(-5))/(1-a))
    return np.where(np.asarray(shape)==0, a*np.exp(-5*u)+(1-a)*np.exp(-slow*u),
                    10**(-u**np.where(np.asarray(shape)==0, 1, shape)))


def unit(a):
    return a/np.maximum(1e-9, np.linalg.norm(a, axis=-1, keepdims=True))


def rotation(yaw=0, pitch=0, roll=0):
    a, b, c = np.radians([yaw, pitch, roll])
    ca, cb, cc = np.cos([a, b, c])
    sa, sb, sc = np.sin([a, b, c])
    return (np.array([[cc,-sc,0],[sc,cc,0],[0,0,1]]) @
            np.array([[1,0,0],[0,cb,-sb],[0,sb,cb]]) @
            np.array([[ca,0,sa],[0,1,0],[-sa,0,ca]]))


def rays(w):
    y, x = np.indices((w*16//9, w))
    return np.stack((x+.5-w/2, y+.5-w*8/9, np.full_like(x, w*3., dtype=float)), axis=-1)/(w*3)


def intersect(d, center, rot, axes=(8., 10., 6.6)):
    """Rayo perspectiva frente a casquete elipsoidal + cilindro elíptico.
    Retorna z de cámara, punto local en mm y normal en coordenadas de cámara.
    """
    o = (-np.asarray(center) @ rot)/axes
    v = (d @ rot)/axes
    depth = np.full(d.shape[:-1], np.inf)
    for dome in (True, False):
        k = np.array([1., float(dome), 1.])
        a = ((v*v) @ k)
        b = v @ (k*o)
        disc = b*b - a*((o*o) @ k - 1)
        z = (-b-np.sqrt(np.maximum(0, disc)))/np.maximum(1e-14, a)
        y = o[1]+v[..., 1]*z
        valid = (disc >= 0) & (z > 0) & ((y <= 0) if dome else (y >= 0))
        depth = np.where(valid, np.minimum(depth, z), depth)
    p = o + v*np.where(np.isfinite(depth), depth, 0)[..., None]
    n = p.copy()
    n[..., 1] = np.minimum(0, p[..., 1])
    return depth, p*axes, unit((n/axes) @ rot.T)


def lighting(n, view, light):
    """Difusa, especular y longitud óptica relativa con límite rasante."""
    nl = np.maximum(0., (n*light).sum(axis=-1))
    nv = np.maximum(0., (n*view).sum(axis=-1))
    h = unit(view+light)
    gloss = np.maximum(0., (n*h).sum(axis=-1))**55
    return .36+.64*nl, gloss, 1+.32*(2-nl-nv)


def encode(linear, gamma=0):
    z = np.clip(linear, 0, 1)
    if gamma:
        return z**(1/gamma)
    return np.where(z <= .0031308, 12.92*z, 1.055*z**(1/2.4)-.055)


def target(meter):
    """AE ponderada por luminancia y balance de grises parcial. Ganancia RGB."""
    avg = np.maximum(.002, meter @ np.array([.213, .715, .072]))
    exposure = np.clip(.32/avg, .55, 2.8)
    wb = np.clip((avg[..., None]/np.maximum(meter, .002))**.48, .68, 1.52)
    return exposure[..., None]*wb


def adapt(previous, goal, dt, tau):
    return previous + (-np.expm1(-dt/tau))*(goal-previous)

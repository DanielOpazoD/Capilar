"""Renderizado por rayos en RGB lineal. El operador se mueve desde t=0."""
import subprocess
import cv2 as cv
import numpy as np
from fisica import (rays, intersect, rotation, remaining, tissue, lighting,
                    unit, target, adapt, encode)
cv.setNumThreads(1)
F = np.float32
LIGHT = unit(np.array([-.40,-.36,-1.]))


def palette(d, center, rot, pigment, sat, delta):
    depth, p, n = intersect(d, center, rot)
    valid = np.isfinite(depth)
    x, y, z = p[valid].T
    diff, shine, path = lighting(n[valid], -unit(d[valid]), LIGHT)
    # Huella superficial en coordenadas de la falange y pliegues de flexión.
    ridge = np.sin(13*np.hypot(x+.7, .72*(y-1))+.6*np.sin(x))
    creases = sum(np.exp(-((y-k-.04*x*x)/.22)**2) for k in [14,15.2,31])
    shade = diff*(.99+.022*ridge-.19*creases)
    weight = np.exp(-((x/5.6)**2+((y+.8)/6.4)**2)**1.45)
    # Polinomio cúbico de color en el déficit de sangre local, precalculado
    # por rayo. Evita repetir la integral espectral en cada cuadro.
    u = np.linspace(0, 1, 4)
    colors = np.stack([tissue(.045-delta*weight*s, pigment, path, sat) for s in u])
    coeff = np.linalg.solve(np.vander(u, increasing=True), colors.reshape(4,-1))
    coeff = coeff.reshape(colors.shape)*shade[:, None]
    coeff[0] += .052*shine[:, None]
    # Segundo foco pequeño variable e independiente de la concentración.
    flash = lighting(n[valid], -unit(d[valid]), unit(np.array([.27, .09,-1])))[1]
    return depth, p, n, coeff.astype(F), flash.astype(F), weight


def occluder(d, bare, x, y, z):
    # Eje casi transversal. El extremo redondeado precede al cuerpo que entra
    # por la derecha. Una elipse dorsal aproxima la uña del operador.
    depth, p, n = intersect(d, (x,y,z), rotation(0,0,-83), (8.7,10.5,6.7))
    ok = np.isfinite(depth)
    diff, shine, _ = lighting(n[ok], -unit(d[ok]), LIGHT)
    rgb = diff[:, None]*([.51,.24,.15] if bare else [.024,.19,.44])
    if bare:
        a,b,c = p[ok].T
        nail = ((a/5.7)**4+((b+1.8)/6.7)**4 < 1) & (c<0)
        rgb[nail] = diff[nail,None]*[.67,.36,.30]
    rgb += (.13 if bare else .062)*shine[:, None]
    return depth, rgb


class Scene:
    def __init__(self, w=144, yaw=0, pitch=0, roll=0, pigment=.06, sat=.92,
                 neighbor=True, glove=True, control=False, auto=True, flash=False, lamp=False,
                 t90=3., shape=1., seed=23, fps=24):
        self.d = d = rays(w)
        self.w, self.glove, self.fps = w, glove, fps
        self.auto, self.flash, self.lamp = auto, flash, lamp
        self.shape, self.t90 = shape, t90
        self.rng = np.random.default_rng(seed)
        self.gain = np.ones(3, dtype=F)
        self.base = (.032+.03*(d[...,0]+.4*d[...,1]))[...,None]*np.array([.65,.91,1.1],F)
        self.base = self.base.astype(F)
        self.depth = np.full(d.shape[:2], np.inf)
        self.n = np.zeros_like(d)
        self.weight = np.zeros_like(self.depth)
        center = np.array([-5.8 if neighbor else 0, -12., 127.])
        rot = rotation(yaw,pitch,roll)
        self.contact = center + rot @ [0.,0.,-6.6]
        if neighbor:
            dep, _, normals, rgb, _, _ = palette(d, center+[18.8,6,5], rotation(-10,0,-4),pigment,sat,0.)
            ok = np.isfinite(dep)
            self.base[ok] = rgb[0]
            self.depth[ok], self.n[ok] = dep[ok], normals[ok]
        dep, _, normals, rgb, shine, weight = palette(d,center,rot,pigment,sat,0 if control else .037)
        visible = dep < self.depth
        ids = visible[np.isfinite(dep)]
        self.active = visible
        self.rgb = rgb[:,ids,:]
        self.spec = shine[ids,None]
        self.depth[visible], self.n[visible] = dep[visible], normals[visible]
        self.weight[visible] = weight[ids]
        self.mask = np.zeros_like(visible)
        self.pre = None

    def render(self, t, debug=False):
        out = self.base.copy()
        # 1 s de reposo, aproximación y presión hasta el inicio de retirada.
        rem = float(remaining(t, self.t90, self.shape))*np.clip((t+1.5)/.32,0,1)
        a,b,c,e = self.rgb
        color = a+F(rem)*(b+F(rem)*(c+F(rem)*e))
        if self.flash:
            color += self.spec*F(.6*np.exp(-max(0,t)/1.3))
        out[self.active] = color
        self.mask.fill(False)
        move = max(0., (-1.55-t)/.4, t/.32)
        if move < 1:
            x,y,z = self.contact
            if move or self.pre is None:
                layer = occluder(self.d, not self.glove, x+33*move,y-3*move,z-6.7-7*move)
                if not move:
                    self.pre = layer
            else:
                layer = self.pre
            dep, rgb = layer
            self.mask = dep < self.depth
            if self.mask.any():
                shadow = cv.GaussianBlur(self.mask.astype(F),(0,0),self.w*.042)
                out *= (1-.43*shadow)[...,None]
                out[self.mask] = rgb[self.mask[np.isfinite(dep)]]
        # Cambio de iluminante temporal. La cámara solo ve la imagen compuesta.
        if self.lamp:
            out *= (1 + np.array([.26,.41,.55], F)*F(np.exp(-max(t,0)/.95)))
        if self.auto:
            meter = cv.mean(out)[0:3]
            self.gain = adapt(self.gain, target(np.asarray(meter)), 1/self.fps, .57).astype(F)
        optical = cv.GaussianBlur(out,(0,0),max(.48,self.w*.003))
        signal = optical*self.gain
        noise = self.rng.standard_normal(signal.shape, dtype=F)*np.sqrt(signal/4200+1.e-6)
        frame = np.rint(255*encode(signal+noise)).astype('uint8')
        if debug:
            return frame, optical, self.gain.copy()
        return frame


def movie(path, cfg, w=144, crf=20):
    scene = Scene(w=w, **cfg)
    fps = scene.fps
    cmd = ['ffmpeg','-nostdin','-v','error','-y','-f','rawvideo','-pixel_format','rgb24',
           '-s',f'{w}x{w*16//9}','-r',str(fps),'-i','pipe:0','-an','-c:v','libx264',
           '-threads','1','-preset','veryfast','-crf',str(crf),'-pix_fmt','yuv420p','-movflags','+faststart',str(path)]
    with subprocess.Popen(cmd, stdin=subprocess.PIPE) as proc:
        for i in range(18*fps):
            proc.stdin.write(scene.render(i/fps-3).tobytes())
    if proc.returncode:
        raise RuntimeError(path)
    return (45+270*scene.contact[:2]/scene.contact[2]+[0,35]).tolist()
